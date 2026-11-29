"""
Retezat example: downscale ERA5 to 50 TopoSUB clusters of the Retezat mountains (config.yml), January 2020 to August
2021, and export the time series for the model CryoGrid.

    python pipeline.py

or, from a terminal: topopyscale run config.yml

get_era5() fetches ERA5 from the Copernicus Climate Data Store into inputs/climate/ERA5.zarr (needs a ~/.cdsapirc,
see the TopoPyScale documentation). Stopped, a run resumes where it stopped: ERA5 fetches only what is missing, and
the downscaling computes only the time steps not yet in the store.
"""
from TopoPyScale import topoclass as tc

# create a topopyscale python object: every value of config.yml is checked before any download
mp = tc.Topoclass('./config.yml')

# ERA5, DEM parameters, clusters, horizons of the cluster centroids, downscaling to the zarr store
# outputs/downscaled/down.zarr (by blocks of points and time steps) with its checks, and the CryoGrid export of
# outputs.exports, one file per cluster
print(mp.run())

# ------ Option: look at the clusters before downscaling
#   mp.run(until='sampling')
#   mp.toposub.plot_clusters_map()
