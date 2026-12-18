"""Select a previous visit while balancing same- and different-place cues."""

import random
import sys
from math import radians

from sklearn.metrics.pairwise import haversine_distances

from ..trac_lib import averageTime


def match_place(CL_data, test_site_GPS, extreme=False):
    """Find the nearest prior stay. An unmatched location receives label -1."""
    ts_GPS_radians = [radians(_) for _ in test_site_GPS]
    criterion = 50/1000.0
    min_dist_loc = sys.maxsize
    temp_clust = 0
    clust = 0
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
    q_generate_stat = 0
    if (min_dist_loc > criterion) or (extreme == 1):
        clust = -1
    else:
        q_generate_stat = 1
    return clust, q_generate_stat


def choose_cue(CL_data, log_DB, clust, q_generate_stat):
    """Select a stay from one person's history and return its midpoint.

    log_DB is an in-memory response table for that same person. A row with
    a nonzero response state is ineligible for reuse.
    """
    exists = log_DB is not None and not log_DB.empty
    rand = 0
    if q_generate_stat == 1:
        if exists:
            same_num = len(log_DB[(log_DB['loc_label'] == clust) & (log_DB['sp_label'] == log_DB['loc_label'])])
            diff_num = len(log_DB[(log_DB['loc_label'] == clust) & (log_DB['sp_label'] != log_DB['loc_label'])])
        else:
            same_num = diff_num = 0

        if same_num == diff_num:
            rand = random.randrange(1,3)
        elif same_num < diff_num:
            rand = 1
        elif same_num > diff_num:
            rand = 2

        if rand == 1:
            temp_CL_data = CL_data[CL_data['cluster'] == clust]
        elif rand == 2:
            temp_CL_data = CL_data[CL_data['cluster'] != clust]
    else:
        temp_CL_data = CL_data

    # If same-place stays run out, try the different-place pool once.
    while True:
        if temp_CL_data.empty:
            if q_generate_stat == 1 and rand == 1:
                temp_CL_data = CL_data[CL_data['cluster'] != clust]
                rand = 2
                continue
            return None
        temp_CL_data_row = temp_CL_data.sample()
        if exists:
            condition = log_DB['rowid'] == temp_CL_data_row['id'].iloc[0]
            if condition.any():
                if (log_DB[condition]['resp_state'] != 0).any():
                    temp_CL_data = temp_CL_data.drop(temp_CL_data_row.index[0])
                    continue
        tcue_time = averageTime(
            temp_CL_data_row['datetime'].iloc[0],
            temp_CL_data_row['leaving_datetime'].iloc[0],
        )
        return temp_CL_data_row['id'].iloc[0], tcue_time
