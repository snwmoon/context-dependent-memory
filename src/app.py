"""Flask routes adapted from the context-dependent memory experiment.

This is the experiment layer of the study application. The host supplies
authenticated request context, study-local time, protected session storage,
database configuration, visit tables, and the original task templates.
The tracker and messaging services are outside this source selection.
"""

import json
import sys
import time
from datetime import datetime
from math import radians

import pandas as pd
from flask import Blueprint, Flask, abort, g, render_template, request, session
from sklearn.metrics.pairwise import haversine_distances

from . import trac_lib
from .experience_sampling.cue_selection import choose_cue, match_place
from .experience_sampling.prompt_timing import prompt_due
from .models import Log, Subject, db

experiment = Blueprint("experiment", __name__)


def create_app(config, prepare_request):
    """The private host supplies configuration and verified request context."""
    app = Flask(__name__)
    app.config.from_mapping(config)
    db.init_app(app)
    app.before_request(prepare_request)
    app.register_blueprint(experiment)
    return app


@experiment.before_request
def require_study_context():
    """Use the host's verified identity rather than a participant ID in the URL."""
    if getattr(g, "subject_id", None) is None:
        abort(403)
    if getattr(g, "is_tracker", False) and request.endpoint != "experiment.tping":
        abort(403)


def get_trial(seq):
    """Restrict both reads and updates to the active study participant."""
    return Log.query.filter_by(
        seq=seq, subject_id=g.subject_id
    ).with_for_update().first_or_404()


def read_fixes():
    """Extract only the five observations needed by the sampling rule."""
    items = request.get_json()
    if not isinstance(items, list):
        abort(400)
    for item in items:
        if not isinstance(item, dict) or not str(item.get("tag", "")).startswith("buoy"):
            continue
        try:
            buoys = json.loads(item["data"]["buoys"])
            if not isinstance(buoys, list) or len(buoys) != 5:
                abort(400)
            for fix in buoys:
                if not isinstance(fix, dict):
                    abort(400)
                fix["lat"] = float(fix["lat"])
                fix["lng"] = float(fix["lng"])
                if not (-90 <= fix["lat"] <= 90 and -180 <= fix["lng"] <= 180):
                    abort(400)
            return buoys
        except (ValueError, TypeError, KeyError):
            abort(400)
    abort(400)


@experiment.post("/tping")
def tping():
    """Decide whether to prompt and choose a past visit for the recall task."""
    if not getattr(g, "is_tracker", False):
        abort(403)
    buoys = read_fixes()
    subject = Subject.query.filter_by(subject_id=g.subject_id).with_for_update().first_or_404()
    now = g.study_now
    history = Log.query.filter_by(subject_id=subject.subject_id).all()
    sent_times = [
        datetime.fromtimestamp(entry.sent_time, tz=now.tzinfo)
        for entry in history if entry.sent_time is not None
    ]
    due, extreme = prompt_due(
        buoys, now, sent_times, subject.date_teststart, subject.date_testend
    )
    if not due:
        return "", 204

    # g.stays is the participant's previously clustered visit table.
    CL_data = g.stays
    if CL_data.empty:
        return "", 204
    sp_data = buoys[4]
    test_site_GPS = [sp_data["lat"], sp_data["lng"]]
    clust, q_generate_stat = match_place(CL_data, test_site_GPS, extreme)

    log_DB = pd.DataFrame.from_records([
        {"rowid": row.rowid, "loc_label": row.loc_label,
         "sp_label": row.sp_label, "resp_state": row.resp_state}
        for row in history
    ])
    cue = choose_cue(CL_data, log_DB, clust, q_generate_stat)
    if cue is None:
        return "", 204

    # Store place labels, not coordinates. The private delivery layer uses seq.
    tROWID, tcue_time = cue
    visit = CL_data.loc[CL_data["id"] == tROWID].iloc[0]
    instance_log = Log(
        rowid=int(tROWID),
        subject_id=subject.subject_id,
        loc_label=int(clust),
        loc_time=int(g.fix_time.timestamp()),
        sp_label=int(visit["cluster"]),
        cue_time=int(tcue_time),
        sent_time=int(now.timestamp()),
        resp_state=0,
        extreme=int(extreme),
    )
    db.session.add(instance_log)
    db.session.commit()
    return {"seq": instance_log.seq}, 201


@experiment.get("/exp2/<int:seq>")
def exp2(seq):
    """Present the cued time and location choices, without revealing the answer."""
    instance_log = get_trial(seq)
    if instance_log.resp_state == 2:
        return render_template("block_multi_access.html")

    temp_cue_time = instance_log.cue_time
    temp_sent_time = instance_log.sent_time
    temp_access_time = instance_log.access_time or int(time.time())
    cue = datetime.fromtimestamp(temp_cue_time, tz=g.study_now.tzinfo)
    diff_seconds = temp_access_time - temp_sent_time
    temp_week_before = trac_lib.getWeekBefore(cue)
    temp_question_num = Log.query.filter(
        Log.subject_id == g.subject_id, Log.seq <= seq
    ).count()

    instance_log.resp_state = 1
    instance_log.access_time = temp_access_time
    instance_log.time_diff = diff_seconds
    db.session.commit()

    TRIAL = {
        "seq": seq,
        "cue_time": {
            "date": cue.strftime("%Y-%m-%d"),
            "day": cue.strftime("%A"),
            "week_before": temp_week_before,
            "hour": cue.strftime("%I"),
            "min": cue.strftime("%M"),
            "ampm": cue.strftime("%p"),
        },
        "access_time": temp_access_time,
        "sent_time": temp_sent_time,
        "resp_state": 1,
        "timeout": 5,
        "time_diff": diff_seconds,
        "question_num": temp_question_num,
    }
    session["TRIAL"] = TRIAL
    return render_template(
        "main_test2.html", clustered_LATLON={"raw": g.place_markers}, TRIAL=TRIAL
    )


def active_trial():
    TRIAL = session.get("TRIAL")
    if not TRIAL:
        abort(409)
    instance_log = get_trial(TRIAL["seq"])
    if instance_log.resp_state != 1:
        abort(409)
    return TRIAL, instance_log


def integer_response(field):
    value = request.form.get(field, type=int)
    if value is None or value < 0:
        abort(400)
    return value


@experiment.post("/expc")
def expc():
    """Match a map selection to the closest stay before asking for confidence."""
    TRIAL, instance_log = active_trial()
    lat = request.form.get("LAT", type=float)
    lon = request.form.get("LON", type=float)
    if lat is None or lon is None or not (-90 <= lat <= 90 and -180 <= lon <= 180):
        abort(400)
    TRIAL["resp_map_rt"] = integer_response("RT_mem")
    CL_data = g.stays
    if CL_data.empty:
        abort(409)

    # Haversine distance takes latitude first. Keep only the nearest label.
    ts_GPS_radians = [radians(lat), radians(lon)]
    min_dist_loc = sys.maxsize
    clust = None
    for i in CL_data.index:
        i_latlon = [CL_data['lat'][i], CL_data['lng'][i]]
        i_radians = [radians(_) for _ in i_latlon]
        dist = haversine_distances([ts_GPS_radians, i_radians])
        dist = dist * 6371000/1000
        dist = dist[0][1]
        temp_clust = CL_data['cluster'][i]
        if dist < min_dist_loc:
            min_dist_loc = dist
            clust = temp_clust
    if clust is None:
        abort(409)
    TRIAL["resp_label"] = int(clust)
    session["TRIAL"] = TRIAL
    return render_template("conf_test.html", TRIAL=TRIAL)


@experiment.post("/expreg")
def expreg():
    """Commit the map choice, confidence rating and both response times together."""
    TRIAL, instance_log = active_trial()
    if "resp_label" not in TRIAL:
        abort(409)
    TRIAL["resp_conf"] = integer_response("conf")
    TRIAL["resp_conf_rt"] = integer_response("RT_conf")

    tRESP_STATE = TRIAL['resp_state'] + 1
    tRESP_CLUST = TRIAL['resp_label']
    tresp_map_rt = TRIAL['resp_map_rt']
    tRESP_CONF = TRIAL['resp_conf']
    tRESP_CONF_RT = TRIAL['resp_conf_rt']
    tACCESS_TIME = TRIAL['access_time']
    tTIME_DIFF = TRIAL['time_diff']
    tSUBMIT_TIME = int(time.time())

    instance_log.resp_state = tRESP_STATE
    instance_log.resp_label = tRESP_CLUST
    instance_log.resp_map_rt = tresp_map_rt
    instance_log.resp_conf = tRESP_CONF
    instance_log.resp_conf_rt = tRESP_CONF_RT
    instance_log.access_time = tACCESS_TIME
    instance_log.time_diff = tTIME_DIFF
    instance_log.submit_time = tSUBMIT_TIME

    instance_sub = Subject.query.filter_by(subject_id=g.subject_id).first_or_404()
    instance_sub.answer_log_num = Subject.answer_log_num + 1
    db.session.commit()
    session.pop("TRIAL", None)
    return render_template("reg_test.html", TRIAL=TRIAL)


@experiment.get("/fin_test")
def fin_test():
    return render_template("fin_test.html")
