"""
Davos example: downscale ERA5 to 100 TopoSUB clusters of a 30 m DEM (config.yml), January 2020, then optionally
simulate the snow cover with FSM and map it.

    python run.py

ERA5 of January 2020 is in inputs/climate/: downscale_climate() converts it to the zarr store inputs/climate/ERA5.zarr.
For another period, set project.start and project.end in config.yml and uncomment mp.get_era5(): it fetches ERA5 from
the Copernicus Climate Data Store (needs a ~/.cdsapirc, see the TopoPyScale documentation).

Running FSM needs its executable, compiled from https://github.com/RichardEssery/FSM, as ./FSM.
"""
import os

import matplotlib.pyplot as plt

from TopoPyScale import topoclass as tc
from TopoPyScale import topo_plot as plot

# ========= STEP 1 ==========
# Load the configuration (keys TopoPyScale does not read are reported) and, for another period, fetch ERA5
mp = tc.Topoclass('./config.yml')
# mp.get_era5()

# ========= STEP 2 ==========
# Compute parameters of the DEM (slope, aspect, sky view factor), then cluster the DEM (TopoSUB)
mp.compute_dem_param()
mp.extract_topo_param()
mp.toposub.plot_clusters_map()
mp.toposub.write_landform()      # map of the clusters, outputs/landform.tif

# ------ Option: downscale to a list of points instead of clusters
# set sampling.method: points and sampling.points.csv_file in config.yml (x, y in the DEM projection)

# ========= STEP 3 ==========
# horizon angles of the cluster centroids (the solar geometry is computed block by block during the downscaling)
mp.compute_horizon()

# ========= STEP 4 ==========
# Downscale to the zarr store outputs/downscaled/down.zarr, then run the physics-consistency checks
mp.downscale_climate()

# ========= STEP 5 ==========
# explore the downscaled dataset. For instance the temperature difference between each point and the first one
(mp.downscaled_pts.t - mp.downscaled_pts.t.isel(point_name=0)).plot.line(x='time', add_legend=False)
plt.title('Air temperature minus that of cluster 0 [K]')
plt.show()

# mean air temperature: each cell of the DEM gets the series of its cluster
t_mean = (mp.downscaled_pts.t.mean(dim='time') - 273.15).assign_attrs(units='°C', long_name='Air temperature')
plot.map_variable(t_mean.to_dataset(name='t'), mp.toposub.ds_param)
plt.title('Mean air temperature, January 2020')
plt.show()

# ========= STEP 6 ==========
# Export to the format of the snow model FSM (or mp.to_netcdf(), mp.to_cryogrid()...)
mp.to_fsm()

# ========= STEP 7 ===========
# Simulate FSM, one run per cluster, CPU_cores at a time, and map the snow depth at the end of the month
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
