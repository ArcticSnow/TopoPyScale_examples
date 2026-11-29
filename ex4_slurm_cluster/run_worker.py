"""
Worker job (slurm_worker.sh, one SLURM array task per hydrological year): downscale one year from September to August,
in its own folder sim_<year>/, simulate the snow cover with FSM and write daily maps of snow depth.

    python run_worker.py <task index, 1 for the first hydrological year of the project>

Needs the outputs of run_master.py (clusters, horizons, ERA5 store) and the FSM executable (./FSM, compiled from
https://github.com/RichardEssery/FSM). Each year writes its own store, sim_<year>/outputs/downscaled/down.zarr, so
that the tasks run in parallel without writing to the same files. The outputs of the master job copied to sim_<year>/
are reused: they record what they were made from, which the year does not change. A task stopped by its time limit
and submitted again resumes the downscaling where it stopped.
"""
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

from TopoPyScale import topoclass as tc
from TopoPyScale import sim_fsm as sim

start_time = datetime.now()
task = int(sys.argv[1])
master = Path.cwd().resolve()
project = tc.Topoclass(str(master / 'config.yml'), overrides={'project.log_file': False})
c = project.config

# hydrological years (ending in August) of the project period, cut to the period
start, end = pd.Timestamp(c.project.start), pd.Timestamp(c.project.end)
first = start.year + (start.month >= 9)
last = end.year + (end.month >= 9)
year = first + task - 1
if year > last:
    sys.exit(f'Task {task}: the project has {last - first + 1} hydrological years ({first} to {last})')
year_start = max(start, pd.Timestamp(f'{year - 1}-09-01'))
year_end = min(end, pd.Timestamp(f'{year}-08-31'))
print(f'---> Task {task}: hydrological year {year}, {year_start:%Y-%m-%d} to {year_end:%Y-%m-%d}')

# folder of the year with the outputs of the master job (a task submitted again keeps its downscaled store)
wdir = master / f'sim_{year}'
(wdir / 'outputs').mkdir(parents=True, exist_ok=True)
for name in [c.outputs.file.df_centroids, c.outputs.file.ds_param, c.outputs.file.da_horizon, 'landform.tif']:
    shutil.copy2(c.outputs.path / name, wdir / 'outputs' / name)
shutil.copy2(master / 'FSM', wdir / 'FSM')

# the project of the year: its period, the shared ERA5 store and DEM of the master folder, outputs in sim_<year>/
mp = tc.Topoclass(str(master / 'config.yml'), overrides={
    'project.directory': str(wdir),
    'project.start': f'{year_start:%Y-%m-%d}',
    'project.end': f'{year_end:%Y-%m-%d}',
    'climate.era5.path': str(c.climate.path),
    'dem.path': str(c.dem.filepath.parent),
    'outputs.file.clean_FSM': True})
mp.downscale_climate()           # sim_<year>/outputs/downscaled/down.zarr, from the ERA5 store of the master job
mp.export()                      # sim_<year>/outputs/FSM_pt_*.txt (outputs.exports)

# FSM: one run per cluster, cpu_cores at a time, daily outputs in sim_<year>/fsm_sims/
os.chdir(wdir)
sim.fsm_sim_parallel(fsm_input='outputs/FSM_pt_*.txt', fsm_nconfig=31, fsm_nave=24, fsm_exec='./FSM',
                     n_core=mp.config.project.parallelization.setting.multicore.CPU_cores)

# daily maps of snow depth on the grid of the DEM, written to sim_<year>/outputs/<YYYYMM>_snow_depth.nc
df = sim.agg_by_var_fsm(var='snd', fsm_path='./fsm_sims')
grid_stack, lats, lons = sim.topo_map_sim(df, n_decimals=3, dtype='float32')
res = float(abs(mp.terrain.x.diff('x')[0]))
sim.write_ncdf(str(wdir), grid_stack, 'snd', 'm', str(mp.config.dem.epsg), res, df.index.array, lats, lons,
               'float32', True, 'snow_depth')

print(f'---> Hydrological year {year} done in {datetime.now() - start_time}')
