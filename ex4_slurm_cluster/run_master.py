"""
Master job (slurm_master.sh): fetch ERA5 for the whole project period into one zarr store, compute the DEM parameters,
the clusters and their horizons. The workers (run_worker.py) then each downscale one hydrological year.

    python run_master.py
"""
from datetime import datetime

from TopoPyScale import topoclass as tc

start_time = datetime.now()
mp = tc.Topoclass('./config.yml')

# ERA5 for the whole period, into <climate.era5.path>/ERA5.zarr. Run again, it fetches only what is missing
mp.get_era5()

# DEM parameters, clusters (outputs/ds_param.nc, outputs/df_centroids.pck) and the map of the clusters
mp.compute_dem_param()
mp.extract_topo_param()
mp.toposub.df_centroids.to_csv('listpoints.csv')
mp.toposub.write_landform()      # outputs/landform.tif, to map the results of the clusters

# horizon angles of the cluster centroids (outputs/da_horizon.nc)
mp.compute_horizon()

print(f'---> Master done in {datetime.now() - start_time}. Submit the workers: sbatch slurm_worker.sh')
