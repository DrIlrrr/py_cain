# py_cain

Scripts for parallel CAIN simulations and automated results analysis.

This project includes Python scripts and Jupyter notebooks for running CAIN
simulations and analyzing electron and photon beam data.

## Contents

- `CAIN_func/py_functions/` — Python helpers for preparing inputs, running
  CAIN, and collecting simulation data.
- `run_cain_shell.py` and `run_cain_shell_using_paralel.py` — simulation
  entry points.
- `initial_param.py` — simulation parameters and output directory settings.
- `*.ipynb` — notebooks for beam conversion, spectrum, brilliance, and
  collimator analysis.
- `make_report.py` — generates an analysis report from simulation data.

## Requirements

Python 3 and the packages used by the scripts and notebooks, including
NumPy, SciPy, Matplotlib, pandas, h5py, Pillow, ReportLab, and Jupyter.

## CAIN executables

The repository includes `CAIN_func/cain_compiled.gcc` (Linux x86_64) and
`CAIN_func/cain_compiled.mac` (macOS x86_64). They may not run on other
operating systems or processor architectures.

## Running

Run commands from the project root. Configure simulation values and output
paths in `initial_param.py` before starting a simulation. Simulation output
directories matching `STAR_*` are excluded from Git.
