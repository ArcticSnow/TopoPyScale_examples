"""
Davos example: downscale ERA5 to 100 TopoSUB clusters of a 30 m DEM (config.yml), January 2020, export to the snow
model FSM, then optionally simulate the snow cover with FSM and map it.

    python run.py

ERA5 of January 2020 is in inputs/climate/, on a grid shifted from the ERA5 grid: run.py converts it once to the zarr
store inputs/climate/ERA5.zarr, which mp.run() (or topopyscale run config.yml) then uses. For another period, set
project.start and project.end in config.yml and delete inputs/climate/ERA5.zarr: mp.run() fetches ERA5 from the
Copernicus Climate Data Store (needs a ~/.cdsapirc, see the TopoPyScale documentation).

Run again, the steps reuse their outputs when nothing they are made from has changed (mp.status() tells what and why).

Running FSM needs its executable, compiled from https://github.com/RichardEssery/FSM, as ./FSM.
"""
import os

import matplotlib.pyplot as plt

from TopoPyScale import fetch_era5 as fe
from TopoPyScale import topoclass as tc
from TopoPyScale import topo_plot as plot

# ========= STEP 1 ==========
# Load the configuration: every value is checked before any computation
mp = tc.Topoclass('./config.yml')

# ERA5 of the netcdf files of inputs/climate/, converted once to the zarr store
store = mp.config.climate.path / mp.config.climate.era5.zarr_store
if not store.exists():
    fe.netcdf_to_zarr(path_to_netcdfs=fe.climate_netcdf_dir(mp.config.climate.path), zarrout=store)

# ========= STEP 2 ==========
# Parameters of the DEM (slope, aspect, sky view factor), then the clusters (TopoSUB)
mp.run(until='sampling')
mp.toposub.plot_clusters_map()
mp.toposub.write_landform()      # map of the clusters, outputs/landform.tif
plt.show()

# ------ Option: downscale to a list of points instead of clusters
# set sampling.method: points and sampling.points.csv_file in config.yml (x, y in the DEM projection)

# ========= STEP 3 ==========
# Horizon angles of the cluster centroids, downscaling to the zarr store outputs/downscaled/down.zarr with the
# physics-consistency checks, and the export to FSM of outputs.exports (outputs/FSM_pt_*.txt)
print(mp.run())

# ========= STEP 4 ==========
# explore the downscaled dataset. For instance the temperature difference between each point and the first one
(mp.downscaled.t - mp.downscaled.t.isel(point_name=0)).plot.line(x='time', add_legend=False)
plt.title('Air temperature minus that of cluster 0 [K]')
plt.show()

# mean air temperature: each cell of the DEM gets the series of its cluster
t_mean = (mp.downscaled.t.mean(dim='time') - 273.15).assign_attrs(units='°C', long_name='Air temperature')
plot.map_variable(t_mean.to_dataset(name='t'), mp.terrain)
plt.title('Mean air temperature, January 2020')
plt.show()

# ------ Option: change the configuration in Python, e.g. 50 clusters, and run again:
#   mp.update({'sampling.toposub.n_clusters': 50})
#   mp.status()      # the clusters, horizons and downscaling are out of date, not the DEM parameters
#   mp.run()         # recomputes only these, and the export
# ------ Option: another export, e.g. mp.export('cryogrid') or mp.export('netcdf')

# ========= STEP 5 ===========
# Simulate FSM, one run per cluster, cpu_cores at a time, and map the snow depth at the end of the month
if os.path.exists('./FSM'):
    from TopoPyScale import sim_fsm as sim

    sim.fsm_sim_parallel(fsm_input='outputs/FSM_pt_*.txt', fsm_nconfig=31, fsm_nave=24, fsm_exec='./FSM',
                         n_core=mp.config.project.parallelization.setting.multicore.CPU_cores)
    df = sim.agg_by_var_fsm(var='snd', fsm_path='./fsm_sims')       # daily snow depth [m], one column per cluster
    grid, lats, lons = sim.topo_map_sim(df.iloc[[-1]], n_decimals=3)  # on the grid of outputs/landform.tif
    plt.imshow(grid, extent=[lons.min(), lons.max(), lats.min(), lats.max()], cmap=plt.cm.Blues)
    plt.colorbar(label='Snow depth [m]')
    plt.title(f'Snow depth on {df.index[-1]:%Y-%m-%d}')
    plt.show()
else:
    print('FSM not found: compile it from https://github.com/RichardEssery/FSM and copy the executable here as ./FSM')
