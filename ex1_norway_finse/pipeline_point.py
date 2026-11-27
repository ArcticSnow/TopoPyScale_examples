"""
Finse example: downscale ERA5 to the weather stations of inputs/dem/station_list.csv (config_point.yml), and export
the time series for the model CryoGrid.

    python pipeline_point.py

ERA5 of Oct-Dec 2018 is in inputs/climate/: get_era5() writes it to the zarr store inputs/climate/ERA5.zarr without
downloading anything. For another period, it fetches what is missing from the Copernicus Climate Data Store (needs a
~/.cdsapirc, see the TopoPyScale documentation).
"""
from TopoPyScale import topoclass as tc

print('\n ------------------------------- \n')
print('Point Downscaling Example')
print('\n ------------------------------- \n')

mp = tc.Topoclass('./config_point.yml')
mp.get_era5()

# terrain parameters of the DEM, then at the stations
mp.compute_dem_param()
mp.extract_topo_param()
mp.compute_horizon()

# downscaling to the zarr store outputs/downscaled/down.zarr (the solar geometry is computed block by block)
mp.downscale_climate()
print(mp.downscaled_pts)

print('---> Exporting downscaled points to CryoGrid formatted files')
mp.to_cryogrid()

print('\n ------------------------------- \n')
print('You may use these files to run simulations with the Julia model CryoGrid.jl')
print('Compare the downscaled time series with the observations: compare_downscaling_to_observation.ipynb')
print('\n ------------------------------- \n')
