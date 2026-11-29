"""
Finse example: downscale ERA5 to the weather station of Finsevatne (config_point.yml), and export the time series for
the model CryoGrid.

    python pipeline_point.py

or, from a terminal: topopyscale run config_point.yml

ERA5 of Oct-Dec 2018 is in inputs/climate/: get_era5() writes it to the zarr store inputs/climate/ERA5.zarr without
downloading anything. For another period, it fetches what is missing from the Copernicus Climate Data Store (needs a
~/.cdsapirc, see the TopoPyScale documentation).
"""
from TopoPyScale import topoclass as tc

print('\n ------------------------------- \n')
print('Point Downscaling Example')
print('\n ------------------------------- \n')

mp = tc.Topoclass('./config_point.yml')

# ERA5, terrain parameters of the DEM and at the station, horizons, downscaling to the zarr store
# outputs/point/downscaled/down.zarr, and the export to CryoGrid of outputs.exports
print(mp.run())
print(mp.downscaled)

print('\n ------------------------------- \n')
print(f'You may use the files {mp.config.outputs.path}/Cryogrid_pt_*.nc to run simulations with the Julia model '
      f'CryoGrid.jl')
print('Compare the downscaled time series with the observations: compare_downscaling_to_observation.ipynb')
print('outputs/point/reproduce.yml holds the complete configuration and software of the run: '
      'topopyscale run outputs/point/reproduce.yml makes the same outputs again')
print('\n ------------------------------- \n')
