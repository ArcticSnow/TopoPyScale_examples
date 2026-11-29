#!/bin/bash
# Master job: ERA5 store, DEM parameters, clusters and horizons (run_master.py). Adapt the #SBATCH lines, the
# environment and the e-mail to your cluster, then: sbatch slurm_master.sh
# Stopped by its time limit, the job submitted again fetches only the ERA5 still missing.

#SBATCH -J tps_master            # job name
#SBATCH -p node                  # partition (required)
#SBATCH -A node                  # account
#SBATCH -q normal                # QOS (required)
#SBATCH -n 4                     # cores: project.cpu_cores of config.yml
#SBATCH -t 8:00:00               # running time
#SBATCH --mem 8000               # memory [MB]
#SBATCH -o LOG_master-%j.out     # standard output (%j: job ID)
#SBATCH -e LOG_master-%j.err     # standard error
#SBATCH --mail-user=you@example.org
#SBATCH --mail-type=ALL          # e-mails when the job starts, ends or fails
pwd; hostname; date

source ~/.bashrc
conda activate downscaling

python run_master.py
