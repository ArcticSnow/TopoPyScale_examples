# TopoPyScale_examples
Set of examples on which to run [TopoPyScale](https://github.com/ArcticSnow/TopoPyScale).

The examples follow **TopoPyScale 1.2**: short `config.yml` files (every key not given takes its default, see
[`config_reference.yml`](https://github.com/ArcticSnow/TopoPyScale/blob/main/TopoPyScale/config_reference.yml)),
the whole project run by `mp.run()` or `topopyscale run`, and outputs that are reused when nothing they are made from
has changed. For TopoPyScale 1.1, use the examples as of commit `ffcf3dd` of this repository; for TopoPyScale 0.x, as
of commit `d9e4d12`.

The example `ex1_norway_finse` contains two Jupyter Notebooks available on [![Binder](https://mybinder.org/badge_logo.svg)](https://mybinder.org/v2/gh/ArcticSnow/TopoPyScale_examples/HEAD)

Contributors:

- Simon Filhol
- Joel Fiddes

## Usage with TopoPyScale

1. Clone the repository, and create the Python environment: `conda env create -f environment.yml`
2. Go to the folder of an example: the project directory is the current folder (`project.directory` not set)
3. Run its script, for instance `python pipeline_test.py`, or the project from a terminal:
   `topopyscale run config_test.yml` (`topopyscale check config_test.yml` checks the config first)

| Example | ERA5 | Runs offline |
|---|---|---|
| `ex1_norway_finse` | Oct-Dec 2018 in `inputs/climate/` | yes |
| `ex2_romania_retezat` | fetched from the CDS (Jan 2020 - Aug 2021) | no |
| `ex3_switzerland_davos` | Jan 2020 in `inputs/climate/` | yes |
| `ex4_slurm_cluster` | fetched from the CDS (1999-2022) | no, a template for SLURM clusters |

Fetching ERA5 from the [Copernicus Climate Data Store](https://cds.climate.copernicus.eu) needs a `~/.cdsapirc` with
your credentials (see the TopoPyScale documentation). `get_era5()`, the first step of `mp.run()`, writes ERA5 to
`inputs/climate/ERA5.zarr` month by month; run again, it fetches only what is missing. Without `climate.era5.plevels`,
it fetches the pressure levels from 1000 hPa up to the first level above the highest cell of the DEM plus 500 m, and
it fetches only the ERA5 fields that the target variables need (`outputs.variables`). The ERA5 files shipped with the
examples are read instead of downloaded.

`Topoclass` checks every value of `config.yml` before any download or computation, and reports the keys that
TopoPyScale does not read, with the key that replaced them. Each config of the examples gives the keys its example
needs; `ex1_norway_finse/config_spatial.yml` also lists the options of the downscaling (`toposcale` section) with
their default values: change them to try the options described in the documentation (Science, Variables and options).
To write a config for another site, `topopyscale init` asks for what it needs, and the config builder of the
documentation shows every key with its help.

Run again, a project reuses the outputs that are up to date: each records what it was made from (settings, input
files, the outputs before it). After a change of `config.yml`, only what the change affects is recomputed, and
`mp.status()` or `topopyscale status` tells which outputs are out of date and why. `outputs/reproduce.yml` holds the
complete configuration and the TopoPyScale that made the outputs: `topopyscale run outputs/reproduce.yml` makes them
again.

Running the snow model FSM needs its executable, compiled from [FSM](https://github.com/RichardEssery/FSM)
(`sh compil.sh` with gfortran) and copied as `./FSM` in the folder of the example.

## Example 1: Finse in Norway

Folder `ex1_norway_finse`: a 100 m ASTER DEM around Finse, October to December 2018. Each config writes its outputs to
its own folder, `outputs/test/`, `outputs/spatial/` or `outputs/point/`, and they share the ERA5 store.

- `pipeline_test.py` (`config_test.yml`): 5 clusters, a quick test of an installation, used to test TopoPyScale. It
  recomputes every step (`mp.run(rerun_from='dem_param')`), so that the test runs the installed TopoPyScale.
- `pipeline_spatial.py` (`config_spatial.yml`): 15 clusters, map of the mean air temperature, export to FSM
  (`outputs.exports: [fsm]`), then optionally FSM runs and a map of the snow depth.
- `pipeline_point.py` (`config_point.yml`): the weather station of Finsevatne, export to CryoGrid. The point must lie on
  the DEM: of the six stations of `inputs/dem/station_list.csv`, only Finsevatne does (`station_list_dem.csv`).
- `ex1_norway.ipynb`: the steps of a project one by one, plots, a change of the number of clusters with `mp.update()`
  and what it recomputes, the number of clusters to choose.
- `compare_downscaling_to_observation.ipynb`: downscaled air temperature, wind and precipitation against the
  observations of Finsevatne (MET Norway, `inputs/obs/`), then the wind with an option of the downscaling, given as an
  override of `config_point.yml`.

## Example 2: Retezat Mountain Range in Romania

Folder `ex2_romania_retezat`: a 90 m SRTM DEM in the Stereo 70 projection (EPSG:3844), 50 clusters, January 2020 to
August 2021, export to CryoGrid (`pipeline.py`, or `topopyscale run config.yml`). `inputs/dem/pt_list_retezat.csv`
lists 162 points for `sampling.method: points`. Stopped, the run resumes where it stopped: ERA5 fetches only what is
missing, and the downscaling computes only the time steps not yet in the store.

## Example 3: Davos in Switzerland

Folder `ex3_switzerland_davos`: a 30 m SRTM DEM, 100 clusters, January 2020 (`run.py`): map of the clusters, of the
mean air temperature, export to FSM, then FSM runs and a map of the snow depth if `./FSM` exists.

The ERA5 files of January 2020 hold 6 pressure levels (300 to 1000 hPa) on a grid shifted from the ERA5 grid, which
`get_era5()` cannot extend: `run.py` converts them once to the zarr store `inputs/climate/ERA5.zarr`, which `mp.run()`
and `topopyscale run config.yml` then use. For another period, delete `inputs/climate/ERA5.zarr` first: `get_era5()`
fetches ERA5 on its grid.

## Example 4: SLURM cluster jobs

Folder `ex4_slurm_cluster`

This example is not intended to be run out of the box but as a guidance for those using SLURM based clusters. It will
need to be adapted to your situation (paths, partition, account, e-mail). If using FSM, the executable will need to be
compiled on your cluster: the `FSM` of the folder was compiled years ago and needs `libgfortran.so.3`.

TopoPyScale downscales a project of any length in one job, by blocks of points (`toposcale.point_block`) and of time
steps (`toposcale.time_block`), with `project.cpu_cores` threads, and a job stopped by its time limit resumes where it
stopped when submitted again. On a cluster whose nodes do not share memory, the work can also be spread over jobs:
here by hydrological year (September to August), each simulated with FSM. The use case is a large part of the Tian
Shan and the Pamir on the WSL Hyperion cluster.

1. The ERA5 store is shared by all the jobs: `climate.era5.path` is an absolute path outside the project.
2. `run_master.py` runs once (`sbatch slurm_master.sh`): ERA5 for the whole period, DEM parameters, clusters and
   horizons (`mp.run(until='horizons')`), and `outputs/landform.tif`.
3. `run_worker.py <task>` runs once per hydrological year, in parallel (`sbatch slurm_worker.sh`, an array of 23 tasks
   for September 1999 to August 2022). Each task works in its own folder `sim_<year>/`: it copies the clusters and
   horizons of the master job, which it reuses as they are up to date, takes the config of the master with the period
   of its year as overrides, downscales to its own zarr store, exports to FSM, runs FSM and writes daily maps of snow
   depth (`sim_<year>/outputs/<YYYYMM>_snow_depth.nc`). The tasks share no file they write.

`--array` in `slurm_worker.sh` must cover the hydrological years of the project period. The workers can be chained to
the master job: `sbatch --dependency=afterok:<master job ID> slurm_worker.sh`.

## Adding an example site

Add a folder with a DEM and a `config.yml` file, written by `topopyscale init` or starting from the config of an
example. To not overload the Github repo with data, exclude the climate data and outputs in the `.gitignore` file,
such as:

```txt
ex2_romania_retezat/inputs/climate/*
ex2_romania_retezat/outputs/*
```

Be mindful of the size of the input DEM. Github limits to file above 50 Mb.
