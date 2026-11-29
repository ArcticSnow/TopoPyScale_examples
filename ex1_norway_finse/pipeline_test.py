"""
Finse example, small and quick (config_test.yml: 5 clusters, Oct-Dec 2018): a test of a TopoPyScale installation.
Runs offline with the ERA5 files of inputs/climate/.

    python pipeline_test.py

Each step is recomputed, even if its outputs of an earlier run are up to date, so that the test runs the installed
TopoPyScale.
"""
from TopoPyScale import topoclass as tc

print('\n ------------------------------- \n')
print('Toposub Spatial Downscaling Test')
print('\n ------------------------------- \n')

mp = tc.Topoclass('./config_test.yml')
status = mp.run(rerun_from='dem_param')     # ERA5, DEM parameters, clusters, horizons, downscaling
print(status)

ds = mp.downscaled
assert ds.sizes['point_name'] == mp.config.sampling.toposub.n_clusters
assert int(ds.t.isnull().sum()) == 0, 'missing values in the downscaled air temperature'
assert (status.state == 'up to date').all(), 'outputs not up to date after the run'
assert (mp.config.outputs.path / 'reproduce.yml').is_file(), 'no outputs/reproduce.yml'
print('---> Test passed for spatial (toposub) downscaling')
