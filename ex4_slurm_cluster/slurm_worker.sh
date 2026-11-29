#!/bin/bash
# Worker jobs, one per hydrological year (run_worker.py <task index>), after the master job:
#   sbatch slurm_worker.sh
# or chained to it: sbatch --dependency=afterok:<master job ID> slurm_worker.sh
# --array must cover the hydrological years of the project: 1-23 for September 1999 to August 2022. A task stopped by
# its time limit, submitted again, resumes its downscaling where it stopped: sbatch --array=<task IDs> slurm_worker.sh

#SBATCH -J tps_worker            # job name
#SBATCH -p node                  # partition (required)
#SBATCH -A node                  # account
#SBATCH -q normal                # QOS (required)
#SBATCH -n 4                     # cores: project.cpu_cores of config.yml
#SBATCH -t 48:00:00              # running time
#SBATCH --mem 8000               # memory [MB]
#SBATCH -o LOG_worker-%j-%a.out  # standard output (%j: job ID, %a: task ID)
#SBATCH -e LOG_worker-%j-%a.err  # standard error
#SBATCH --array=1-23             # one task per hydrological year
#SBATCH --mail-user=you@example.org
#SBATCH --mail-type=ALL
pwd; hostname; date

source ~/.bashrc
conda activate downscaling

python run_worker.py ${SLURM_ARRAY_TASK_ID}
