"""Timing logic extracted from the study app, without messaging or logging."""

from itertools import combinations
from math import radians

import numpy as np
from sklearn.metrics.pairwise import haversine_distances


def maximum_separation(buoys):
    """Measure the largest pairwise distance in a window of five GPS fixes."""
    if len(buoys) != 5:
        raise ValueError("Expected five consecutive fixes.")
    index = [0, 1, 2, 3, 4]
    index = list(combinations(index, 2))
    max_dist_loc = 0
    for i, j in index:
        i_latlon = [buoys[i]["lat"], buoys[i]["lng"]]
        j_latlon = [buoys[j]["lat"], buoys[j]["lng"]]
        i_radians = [radians(_) for _ in i_latlon]
        j_radians = [radians(_) for _ in j_latlon]
        dist = haversine_distances([i_radians, j_radians])
        dist = dist * 6371000/1000
        dist = dist[0][1]
        if dist > max_dist_loc:
            max_dist_loc = dist
    return max_dist_loc


def prompt_due(buoys, now, sent_times, start, end):
    """Apply eligibility, hourly limits, and the original minute-dependent draw.

    All timestamps should use the same local time zone. The second return
    value marks a late prompt for which location matching is bypassed.
    """
    if not start < now < end or not 10 <= now.hour < 22:
        return False, False
    if any(t.date() == now.date() and t.hour == now.hour for t in sent_times):
        return False, False
    if now.minute >= 55:
        return True, True
    if maximum_separation(buoys) >= 50 / 1000.0:
        return False, False

    crit_send_time = 50
    temp_param = min(now.minute, crit_send_time)
    temp_P = 1/(crit_send_time+1-temp_param)
    random_decision = np.random.binomial(1, temp_P)
    return bool(random_decision), False
