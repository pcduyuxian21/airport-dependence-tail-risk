# Spatially dependent airport capacity degradation and network tail risk

Code, public inputs and results for the study of how spatial dependence among airport capacity
degradations changes the tail risk (conditional value-at-risk, CVaR) of national air transport networks
in China and the United States (US), 2024-2025.

## Contents

```
src/ress/    analysis code (recovery linear program, dependence decomposition, tail importance,
             dependence models, exact benchmark, hardening, sensitivity)
src/plots/   plotting scripts; they read only results/plotdata and results/harden
data/processed/   US network and US daily airport states derived from public data
data/external/    OurAirports coordinates and BTS T-100 segment files
data/external/bts/   place the BTS on-time performance files here (not included, see below)
data/restricted/     placeholder for the Chinese inputs (not included, see below)
results/     US results, exact benchmark results and published aggregates for both countries
```

## Data

- **US flights.** Reporting Carrier On-Time Performance, Bureau of Transportation Statistics (BTS),
  https://www.transtats.bts.gov. Download the monthly files for 2024-2025 and save them as
  `data/external/bts/bts_on_time_YYYY_MM.zip`.
- **US network.** BTS T-100 Domestic Segment (All Carriers), 2025, included in `data/external/t100`.
- **Airport coordinates.** OurAirports, https://ourairports.com/data/, included as `data/external/ourairports.csv`.
- **Chinese flights.** The flight operation records of the Civil Aviation Administration of China (CAAC) are
  not publicly available and are not included. The same applies to all airport-day states and networks derived
  from them. The Chinese pipeline (`01_extract_flights.py`, `02_states.py`, `03_network.py`) expects these inputs
  in `data/restricted`. Results for China are provided only as the aggregates reported in the article.

## Requirements

Python 3.11 and the packages in `requirements.txt`. Linear programs are solved with the open-source
HiGHS solver through `highspy`.

```
pip install -r requirements.txt
```

## Quick check

Run from `src/ress` (PowerShell syntax shown; use `export` on Linux or macOS):

```
$env:REGION="us"; $env:YEAR="2025"; $env:NETWORK="network_us.pkl"
python 04_run.py --smoke
```

This evaluates September 2025 for the US network with three within-month permutations and finishes in under a
minute. Then regenerate the figures from the saved results:

```
cd ../plots
python fig_dependence.py; python fig_mechanism.py; python fig_radius.py
python fig_models2.py; python fig_harden.py; python fig_models.py
```

Figures are written to `figures/`.

## Full US pipeline

| Step | Script | Output |
|---|---|---|
| Daily states | `us_01_states.py` | `data/processed/us_states_YYYY.parquet` |
| Network | `us_02_network.py` | `data/processed/network_us.pkl` |
| Observed and independent losses, tail importance | `04_run.py` (see `run_us_core.ps1`) | `results/core/core_us_full_YYYY.npz` |
| Dependence models and synthetic years | `07_depmodels.py` (see `run_models.ps1`) | `results/depmodels/` |
| Pairwise ledger | `10_pairs.py` | `results/pairs/` |
| Exact benchmark on enumerable networks | `08_benchmark.py` | `results/benchmark/bench_full.csv` |
| Figure and table summaries | `12_plotdata.py`, `13_datasum.py`, `15_maxcount.py`, `16_modeltable.py` | `results/plotdata/` |

The Chinese counterparts (`04_run.py` with `REGION=cn`, `05_baselines.py`, `06_harden.py`, `09_modelti.py`,
`11_sens.py`, `run_radius.ps1`, `run_sens.ps1`) need the restricted inputs.

## Figures and tables

| Item | Script | Input |
|---|---|---|
| Fig. 2 | `src/plots/fig_dependence.py` | `results/plotdata` |
| Fig. 3, Table 4 | `src/plots/fig_mechanism.py`, `10_pairs.py` | `results/plotdata`, `results/pairs` |
| Fig. 4 | `src/plots/fig_radius.py` | `results/plotdata/radius.csv` |
| Fig. 5, Table 5 | `src/plots/fig_models2.py`, `16_modeltable.py` | `results/plotdata/model_table.csv` |
| Table 6 | `08_benchmark.py` | `results/benchmark/bench_full.csv` |
| Fig. 6 | `src/plots/fig_harden.py` | `results/harden` |
| Table 7 | `11_sens.py` | `results/sens/sens.csv` |
| Fig. S1 | `src/plots/fig_models.py` | `results/plotdata/exceedance.csv` |

## License

The code is released under the MIT License. The BTS and OurAirports data are public; please cite their
providers when you use them.
