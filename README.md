# Electricity Data Pipeline

Python pipeline that downloads, cleans and analyses French electricity data from the Enedis open data API: PV, wind and total production, every half-hour since January 2021.

**Melaku ADHANA** - MSc Electrical Engineering for Smart Grids and Buildings, Grenoble INP - Ense3

This is my corrected version of "Machine Learning Project 1 - Electricity Data Pipeline", a course project made by a team of two students in November 2025. The [original project](https://gricad-gitlab.univ-grenoble-alpes.fr/malhorta/ml_sp_malhotra_adhana) is on the university GitLab.

## How it works

| Step | Script | Result |
|---|---|---|
| Bronze | `src/extract.py` | Raw data, one JSON file per day |
| Silver | `src/transform.py` | Clean SQLite table, one record per half-hour |
| Gold | `src/analyze.py` | Missing data, and minimum and maximum power for each season |
| Charts | `src/visualize.py` | Production over time and seasonal maximum |

## How to run

```
pip install -r requirements.txt
python src/extract.py
python src/transform.py
python src/analyze.py
python src/visualize.py
```

The first step makes one request for each day since 2021, so it takes time.

## Result from the original project

The highest PV power in summer more than doubled, from about 7.8 GW in 2021 to about 17.7 GW in 2025 (values read from the charts).

## Changes from the original project

- Duplicate half-hours are removed
- Four seasons are used in all the results
- Missing data is counted for each half-hour, not only for each day
- A failed download is reported and is not saved as an empty day
- All the charts use tables made by the pipeline

## Limits

The project covers data preparation and analysis. It does not include a trained model.

Data: [Enedis open data](https://data.enedis.fr), dataset `bilan-electrique-demi-heure`.
