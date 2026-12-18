"""Stay detection adapted from the location preprocessing code."""


def detect_stays(trajectory, *, accuracy_m, radius_km, minutes):
    """Find stays for one person's time-ordered scikit-mobility trajectory."""
    from skmob.preprocessing import detection

    if min(accuracy_m, radius_km, minutes) <= 0:
        raise ValueError("Accuracy cutoff, radius and duration must be positive.")
    filtered = trajectory.loc[trajectory["accuracy"] < accuracy_m]
    # Split observations across gaps rather than counting missing time as a stay.
    return detection.stay_locations(
        filtered,
        stop_radius_factor=0.0,
        minutes_for_a_stop=minutes,
        spatial_radius_km=radius_km,
        leaving_time=True,
        no_data_for_minutes=minutes / 2,
    )
