"""
Worker job (slurm_worker.sh, one SLURM array task per hydrological year): downscale one year from September to August,
in its own folder sim_<year>/, simulate the snow cover with FSM and write daily maps of snow depth.

    python run_worker.py <task index, 1 for the first hydrological year of the project>

Needs the outputs of run_master.py (clusters, horizons, ERA5 store) and the FSM executable (./FSM, compiled from
https://github.com/RichardEssery/FSM). Each year writes its own store, sim_<year>/outputs/downscaled/down.zarr, so
that the tasks run in parallel without writing to the same files.
"""
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
import yaml

from TopoPyScale import topoclass as tc
from TopoPyScale import sim_fsm as sim

start_time = datetime.now()
task = int(sys.argv[1])
master = Path.cwd().resolve()
config = yaml.safe_load(open(master / 'config.yml'))

# hydrological years (ending in August) of the project period, cut to the period
start, end = pd.Timestamp(config['project']['start']), pd.Timestamp(config['project']['end'])
first = start.year + (start.month >= 9)
last = end.year + (end.month >= 9)
year = first + task - 1
if year > last:
    sys.exit(f'Task {task}: the project has {last - first + 1} hydrological years ({first} to {last})')
year_start = max(start, pd.Timestamp(f'{year - 1}-09-01'))
year_end = min(end, pd.Timestamp(f'{year}-08-31'))
print(f'---> Task {task}: hydrological year {year}, {year_start:%Y-%m-%d} to {year_end:%Y-%m-%d}')

# folder of the year with the outputs of the master job
wdir = master / f'sim_{year}'
shutil.rmtree(wdir, ignore_errors=True)
(wdir / 'outputs').mkdir(parents=True)
outputs = master / (config['outputs'].get('directory') or 'outputs')
for name in [config['outputs']['file']['df_centroids'], config['outputs']['file']['ds_param'],
             config['outputs']['file']['da_horizon'], 'landform.tif']:
    shutil.copy(outputs / name, wdir / 'outputs' / name)
shutil.copy(master / 'FSM', wdir / 'FSM')

# configuration of the year: its period, the shared ERA5 store and DEM, outputs in sim_<year>/outputs
climate_path = Path(config['climate']['era5']['path'])
config['climate']['era5']['path'] = str(climate_path if climate_path.is_absolute() else master / climate_path)
config['dem']['path'] = str(master / (config['dem'].get('path') or 'inputs/dem'))
config['project'].update(directory=str(wdir), start=f'{year_start:%Y-%m-%d}', end=f'{year_end:%Y-%m-%d}')
config['outputs']['directory'] = 'outputs'
config['outputs']['file']['clean_outputs'] = False
with open(wdir / 'config.yml', 'w') as f:
    yaml.safe_dump(config, f, sort_keys=False)

mp = tc.Topoclass(str(wdir / 'config.yml'))
mp.load_project()                # clusters, DEM parameters and horizons of the master job
mp.downscale_climate()
mp.to_fsm()                      # sim_<year>/outputs/FSM_pt_*.txt

# FSM: one run per cluster, CPU_cores at a time, daily outputs in sim_<year>/fsm_sims/
os.chdir(wdir)
sim.fsm_sim_parallel(fsm_input='outputs/FSM_pt_*.txt', fsm_nconfig=31, fsm_nave=24, fsm_exec='./FSM',
                     n_core=mp.config.project.parallelization.setting.multicore.CPU_cores)

# daily maps of snow depth on the grid of the DEM, written to sim_<year>/outputs/<YYYYMM>_snow_depth.nc
df = sim.agg_by_var_fsm(var='snd', fsm_path='./fsm_sims')
grid_stack, lats, lons = sim.topo_map_sim(df, n_decimals=3, dtype='float32')
res = float(abs(mp.toposub.ds_param.x.diff('x')[0]))
sim.write_ncdf(str(wdir), grid_stack, 'snd', 'm', str(mp.config.dem.epsg), res, df.index.array, lats, lons,
               'float32', True, 'snow_depth')

print(f'---> Hydrological year {year} done in {datetime.now() - start_time}')
