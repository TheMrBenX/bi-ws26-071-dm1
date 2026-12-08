# Predicting the Traffic Impact of US Road Accidents

Business Intelligence 2026W (TU Wien, 188.429) – Assignment 3: Data Analytics – Group 071
Gerson Gjoni (Person A, 12630257) · Ben Barth (Person B, 12317236)

A CRISP-DM project on the US Accidents dataset: 4-class classification of accident `Severity`
(impact on traffic) at the time an accident is reported. The pipeline and the business understanding
are drawn in Tool4Boxology (`us_accidents.boxology`); the generated notebook records every cell run
as a PROV-O trace in `notebook/us_accidents_severity_crispdm/provenance/`.

## Repository layout

| Path | Content |
|---|---|
| `us_accidents.boxology` | T4B drawing: pipeline, objectives, success criteria, metrics, risks |
| `notebook/us_accidents_severity_crispdm/` | generated notebook, project model (`.ttl`), `provenance/`, `figures/` |
| `notebook/us_accidents_sample_100k.csv`, `..._50k.csv` | reproducible samples of the dataset (see below) |
| `notebook/us_accidents_sample_manifest.json` | checksums and settings of the sampling |
| `scripts/sample_us_accidents.py` | creates the samples from the full dataset |
| `environment-dm1.yaml` | conda environment |
| `PLAN_DM1.md` | the group's working plan and decisions |

## Reproduce

```bash
conda env create -f environment-dm1.yaml && conda activate dm1
# optional - the samples are already in the repository:
# download US_Accidents_March23.csv from Kaggle into data/, then
python scripts/sample_us_accidents.py data/US_Accidents_March23.csv notebook/
cd notebook/us_accidents_severity_crispdm && jupyter lab   # run the cells from the top
```

## Data

US Accidents (2016–2023), Sobhan Moosavi et al., https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents,
licensed [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).
Please cite: Moosavi, S., Samavatian, M. H., Parthasarathy, S., Ramnath, R. (2019). *A Countrywide Traffic
Accident Dataset.* arXiv:1906.05409; and Moosavi et al. (2019). *Accident Risk Prediction based on
Heterogeneous Sparse Data: New Dataset and Insights.* ACM SIGSPATIAL 2019.
The sample files in this repository are subsets of that dataset (rows unchanged) and are shared under the same license.

## Licenses

- **Code** (notebook code, `scripts/`): MIT – see [LICENSE](LICENSE).
- **All other content** (data samples, figures, provenance traces, T4B drawing, report):
  [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/) – derived from the US Accidents
  dataset, whose license requires attribution, non-commercial use and sharing under the same license.
