"""Group stays within a person. Never pool trajectories across people."""


def cluster_stays(stays, *, radius_km, min_samples):
    """Return the original stay rows with a place label for each visit."""
    from skmob.preprocessing import clustering

    return clustering.cluster(
        stays, cluster_radius_km=radius_km, min_samples=min_samples
    )


def summarize_places(labeled_stays):
    """Summarize repeated visits without treating noise as a shared place."""
    assigned = labeled_stays.loc[labeled_stays["cluster"] >= 0]
    return assigned.groupby("cluster").agg(
        lat=("lat", "median"),
        lng=("lng", "median"),
        visits=("cluster", "size"),
    )
