"""
Finse example, small and quick (config_test.yml: 5 clusters, Oct-Dec 2018): a test of a TopoPyScale installation.
Runs offline with the ERA5 files of inputs/climate/.

    python pipeline_test.py
"""
from TopoPyScale import topoclass as tc

print('\n ------------------------------- \n')
print('Toposub Spatial Downscaling Test')
print('\n ------------------------------- \n')

mp = tc.Topoclass('./config_test.yml')
mp.get_era5()
mp.compute_dem_param()
mp.extract_topo_param()
mp.compute_horizon()
mp.downscale_climate()

ds = mp.downscaled_pts
assert ds.sizes['point_name'] == mp.config.sampling.toposub.n_clusters
assert int(ds.t.isnull().sum()) == 0, 'missing values in the downscaled air temperature'
print('---> Test passed for spatial (toposub) downscaling')
