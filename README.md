# Glucose without a lactate record was most common 8–12 h after ICU entry

Prepared for Droplet Scientific by Rounak Das, 16 December 2026

In the highest interval, 26.9% of eligible stays had a glucose entry without a lactate entry. In the first four hours the share was 21.2%. These are separate four-hour snapshots from the first two days of intensive care. They give a device team a concrete question for a hospital partner about how much intermittent sampling appears in its data.

## Data and checks

Pulled on 16 December 2026.

- [MIMIC-IV Clinical Database Demo v2.2](https://physionet.org/content/mimic-iv-demo/2.2/)
- [Open Database License (ODbL) 1.0](https://physionet.org/content/mimic-iv-demo/view-license/2.2/)
- [Lab events](https://physionet.org/files/mimic-iv-demo/2.2/hosp/labevents.csv.gz)
- [Test dictionary](https://physionet.org/files/mimic-iv-demo/2.2/hosp/d_labitems.csv.gz)
- [ICU stays](https://physionet.org/files/mimic-iv-demo/2.2/icu/icustays.csv.gz)

This analysis contains information from MIMIC-IV Clinical Database Demo v2.2 by Johnson and colleagues, PhysioNet (2023), available under the Open Database License 1.0. We matched numeric blood results to exactly one of 140 ICU stays by patient, admission and chart time. We kept 941 unique stay, test and time combinations. Each four-hour interval includes its start and excludes its end. Counts include only stays spanning the full interval. A stay counts once per test per interval.

Highest percentage of eligible stays with glucose but no lactate entry first. Ties favour earlier intervals.

This small, mixed ICU demo cannot estimate neuro-intensive care demand. Stays recur across windows and people can have several stays. No lab entry does not imply a missed test or a need to test. Blood results are distinct from tissue monitoring. Only aggregate counts are shown.

## Reproduce the analysis

Use Python 3.12 and curl. In a new virtual environment run the following commands in this directory.

```sh
python analyse.py
python render.py
```

The analysis downloads public data into a local .cache directory. Use a fresh directory to check for source revisions. It writes data.csv, analysis.json and quality-report.txt, including ten rows sampled with seed 161226. The second script builds index.html. Open it directly in a browser. Data are embedded in the page and search works locally.

The published text reflects the dated extract. Check the findings, order and suggested follow-up questions before using a later release. Original data rights remain with the respective publishers.
