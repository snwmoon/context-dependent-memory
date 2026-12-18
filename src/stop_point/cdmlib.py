"""GPS filtering, stay detection and place clustering for one trajectory."""

import matplotlib.pyplot as plt
import numpy
import pandas as pd
import skmob
from skmob.preprocessing import clustering, detection, filtering


def makeMaps(tdf, stop_area_km, stop_min, max_accu, plot=False):
    """Filter by speed and accuracy before locating stationary intervals."""
    ftdf0 = filtering.filter(tdf, max_speed_kmh=300.)
    n_deleted_points = len(tdf) - len(ftdf0)
    ftdf = ftdf0.loc[ ftdf0['accuracy'] < max_accu ]
    n_deleted_points2 = len(ftdf0) - len(ftdf)

    if plot:
        plt.figure(1, figsize=(12,8))
        plt.hist(ftdf0['accuracy'], bins=numpy.arange(0,1000,5), color='#1B5DA2')
        plt.xlim([-5, 120])
        plt.xlabel('accuracy (m)')
        plt.axvline(x=max_accu, color='#E62806', ls='--')
        plt.title('filtered %2.1f %%'%((1.0-len(ftdf)/len(ftdf0))*100.0))
        plt.tight_layout()

    # The radius factor is specific to this study.
    rad_factor = 0.0
    stdf2 = detection.stay_locations(ftdf, stop_radius_factor=rad_factor, minutes_for_a_stop=stop_min,
                                  spatial_radius_km=stop_area_km, leaving_time=True,
                                  no_data_for_minutes=stop_min/2)

    if plot:
        stop_area_km1 = 0.00/1000.0
        stop_min1 = 0.000
        stdf = detection.stay_locations(ftdf, stop_radius_factor=rad_factor, minutes_for_a_stop=stop_min1, spatial_radius_km=stop_area_km1, leaving_time=True)
        m2 = stdf.plot_trajectory(max_users=1, start_end_markers=True, weight=3, opacity=.2, hex_color='#773CC0', max_points=None)
        stdf2.plot_stops(max_users=1, map_f=m2, hex_color='#00A4E3',radius=6)

    OUT = {'tdf':tdf, 'ftdf':ftdf, 'ftdf0':ftdf0,  'stdf2':stdf2}

    return OUT


def makeClusters(tempPOS, eps, msamples, plot=False):
    """Cluster stay points and compute median coordinates per cluster."""
    cstdf = clustering.cluster(tempPOS, cluster_radius_km=eps, min_samples=msamples)
    cluDATA = []
    for C in numpy.sort(cstdf['cluster'].unique()):
        cluDATA.append([C,
                       numpy.median(cstdf[cstdf['cluster']==C]['lat']),
                       numpy.median(cstdf[cstdf['cluster']==C]['lng']),
                       len(cstdf[cstdf['cluster']==C]['lng']),
                        ])

    df_cluDATA = pd.DataFrame.from_records(cluDATA)
    df_cluDATA['datetime'] = [cstdf['datetime'].iloc[0]]*len(cluDATA)

    df_cluDATA.columns = ['cluster', 'lat', 'lng', 'numbSpInCluster', 'datetime']

    tdf_cluster = skmob.TrajDataFrame(df_cluDATA, latitude='lat', longitude='lng', datetime='datetime')

    if plot:
        m1 = tdf_cluster.plot_stops(max_users=len(cstdf['cluster'].unique()), radius=30, opacity=0.25)
        cstdf.plot_stops(max_users=len(cstdf), map_f=m1, radius=3, opacity=0.7)

    OUT = {'cstdf':cstdf, 'tdf_cluster':tdf_cluster, 'df_cluDATA':df_cluDATA}

    return OUT
