"""
Finse example: downscale ERA5 to TopoSUB clusters of the DEM (config_spatial.yml), export the time series for the snow
model FSM, and optionally run FSM and map its outputs.

    python pipeline_spatial.py

ERA5 of Oct-Dec 2018 is in inputs/climate/: get_era5() writes it to the zarr store inputs/climate/ERA5.zarr without
downloading anything. For another period, it fetches what is missing from the Copernicus Climate Data Store (needs a
~/.cdsapirc, see the TopoPyScale documentation).

Running FSM needs its executable, compiled from https://github.com/RichardEssery/FSM, as ./FSM.
"""
import os

import matplotlib.pyplot as plt

from TopoPyScale import topoclass as tc
from TopoPyScale import topo_plot as plot

print('\n ------------------------------- \n')
print('Toposub Spatial Downscaling Example')
print('\n ------------------------------- \n')

mp = tc.Topoclass('./config_spatial.yml')
mp.get_era5()

# terrain parameters, clusters (TopoSUB) and horizons of the cluster centroids
mp.compute_dem_param()
mp.extract_topo_param()
mp.compute_horizon()

# downscaling to the zarr store outputs/downscaled/down.zarr
mp.downscale_climate()

# map of the mean air temperature: each cell of the DEM gets the series of its cluster
t_mean = (mp.downscaled_pts.t.mean(dim='time') - 273.15).assign_attrs(units='°C', long_name='Air temperature')
plot.map_variable(t_mean.to_dataset(name='t'), mp.toposub.ds_param)
plt.title('Mean air temperature [°C], Oct-Dec 2018')
plt.show()

print('---> Exporting downscaled clusters to FSM formatted files')
mp.to_fsm()
print('\n ------------------------------- \n')
print('You may use these files to run simulations with the Fortran model FSM')

if os.path.exists('./FSM') and input('Run FSM? (y/n) ') == 'y':
    from TopoPyScale import sim_fsm as sim

    # one FSM run per cluster, CPU_cores at a time, daily outputs in fsm_sims/
    sim.fsm_sim_parallel(fsm_input='outputs/FSM_pt_*.txt', fsm_nconfig=31, fsm_nave=24, fsm_exec='./FSM',
                         n_core=mp.config.project.parallelization.setting.multicore.CPU_cores)

    # ground surface temperature of every cluster
    df = sim.agg_by_var_fsm(var='gst', fsm_path='./fsm_sims')
    df.plot(legend=False)
    plt.ylabel('Ground surface temperature [$^{o}C$]')
    plt.show()

    # map of the mean snow depth
    ds_fsm = sim.to_dataset(fsm_path='./fsm_sims/')
    n_digits = len(mp.downscaled_pts.point_name.values[0])
    snd = ds_fsm.snd.mean(dim='time').rename(point_id='point_name')
    snd['point_name'] = [str(i).zfill(n_digits) for i in snd.point_name.values]
    plot.map_variable(snd.to_dataset(), mp.toposub.ds_param, cmap=plt.cm.Blues)
    plt.title('Mean snow depth [m], Oct-Dec 2018')
    plt.show()

print('\n ------------------------------- \n')
