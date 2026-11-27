"""
Retezat example: downscale ERA5 to 50 TopoSUB clusters of the Retezat mountains (config.yml), January 2020 to August
2021, and export the time series for the model CryoGrid.

    python pipeline.py

get_era5() fetches ERA5 from the Copernicus Climate Data Store into inputs/climate/ERA5.zarr (needs a ~/.cdsapirc,
see the TopoPyScale documentation). Run again, it fetches only what is missing.
"""
from TopoPyScale import topoclass as tc

# create a topopyscale python object (keys TopoPyScale does not read are reported)
mp = tc.Topoclass('./config.yml')
mp.get_era5()

# Downscaling preparation routines: DEM parameters, clusters, horizons of the cluster centroids
mp.compute_dem_param()
mp.extract_topo_param()
mp.compute_horizon()

# Downscaling to the zarr store outputs/downscaled/down.zarr (by blocks of points and time steps), then checks
mp.downscale_climate()

# Export in CryoGrid format, one file per cluster
mp.to_cryogrid()
