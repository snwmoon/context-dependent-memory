"""Selected study tables from the original Flask application.

The public schema keeps visit labels and timing measures. Device mappings,
account details, and raw coordinates are excluded.
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Subject(db.Model):
    """One study window and response counter per participant."""

    __tablename__ = "subject_info"
    subject_id = db.Column(db.Integer, primary_key=True)
    date_teststart = db.Column(db.DateTime(timezone=True))
    date_testend = db.Column(db.DateTime(timezone=True))
    answer_log_num = db.Column(db.Integer, nullable=False, default=0)


class Log(db.Model):
    """One prompted recall trial. All event times are Unix seconds."""

    __tablename__ = "log_info"
    seq = db.Column(db.Integer, primary_key=True)
    subject_id = db.Column(db.Integer, db.ForeignKey("subject_info.subject_id"), index=True)
    # rowid identifies the cued visit, not the current trial.
    rowid = db.Column(db.Integer)
    extreme = db.Column(db.Integer)
    loc_label = db.Column(db.Integer)
    loc_time = db.Column(db.Integer)
    sp_label = db.Column(db.Integer)
    cue_time = db.Column(db.Integer)

    # 0 = prompted, 1 = opened, 2 = submitted
    resp_state = db.Column(db.Integer, nullable=False, default=0)
    resp_label = db.Column(db.Integer)
    resp_conf = db.Column(db.Integer)
    resp_map_rt = db.Column(db.Integer)
    resp_conf_rt = db.Column(db.Integer)

    sent_time = db.Column(db.Integer)
    time_diff = db.Column(db.Integer)
    access_time = db.Column(db.Integer)
    submit_time = db.Column(db.Integer)
