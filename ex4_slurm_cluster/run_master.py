"""
Master job (slurm_master.sh): fetch ERA5 for the whole project period into one zarr store, compute the DEM parameters,
the clusters and their horizons. The workers (run_worker.py) then each downscale one hydrological year.

    python run_master.py

Run again, for instance after the time limit of the job, it fetches only what is missing and reuses the outputs that
are up to date.
"""
from datetime import datetime

from TopoPyScale import topoclass as tc

start_time = datetime.now()
mp = tc.Topoclass('./config.yml')

# ERA5 for the whole period into <climate.era5.path>/ERA5.zarr, DEM parameters and clusters (outputs/ds_param.nc,
# outputs/df_centroids.pck), horizon angles of the cluster centroids (outputs/da_horizon.nc)
print(mp.run(until='horizons'))
mp.points.to_csv('listpoints.csv')
mp.toposub.write_landform()      # outputs/landform.tif, to map the results of the clusters

print(f'---> Master done in {datetime.now() - start_time}. Submit the workers: sbatch slurm_worker.sh')
