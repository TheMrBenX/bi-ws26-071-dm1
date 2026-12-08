# BI 2026W – Assignment 3 (Data Analytics, DM1) – Group 071 – Shared plan & AI context

> **For AI assistants reading this file:** this is the agreed plan of both group members.
> Treat it as the source of truth. Do **not** silently change box names, file names or ownership.
> If you think something here is wrong or a requirement is missed, **say so to your user** so both
> students can agree first and this file gets updated. Never edit the other student's cells without being asked.

**Interim deadline: Fri 11 Dec 2026** – Sections 1, 2, 3 (Business Understanding, Data Understanding, Data Preparation).
Final deadline: Mon 11 Jan 2027 – complete report (Sections 1–7).
Official specs: `261130_BI_Assignment2_Analytics_WS26.pdf` (the assignment sheet, despite the file name)
and `BI_T4B_manual_261126.pdf` (how T4B and the notebook work). Worked example: `BI_house_price_prediction_with_provenance_crispdm_261126/`.
Repository: **https://github.com/TheMrBenX/bi-ws26-071-dm1** (public, Assignment 3 only; moved out of the private
`bi-ws26-071` repo on 5 Dec so that the graders can open it – the assignment asks for a repository with a license and PID).

---

## 0. What the assignment is (short version)

A full ML project on one public dataset, following CRISP-DM, documented mainly as **provenance**:
1. Draw the pipeline + business understanding (objectives, success criteria, metrics with thresholds, risks) in **T4B** (t4b.komunitech.id).
2. Export the generated **Jupyter notebook** (one cell per box); write code only between `# >>> YOUR CODE >>>` and `# <<< YOUR CODE <<<`.
3. Every cell run writes a PROV-O trace to `provenance/<run id>/` and sends it to the course triplestore.
   Decisions and interpretations go into the record with `s.note("...")` / `s.add(pred, value)`; who did it with `s.associatedWith("res:...")`.
4. Short report in **ACM 2-column** format (Overleaf), built from the drawing, the notebook outputs and SPARQL queries over the provenance.

Grading is mostly based on the provenance + notes. **Never delete anything from `provenance/`**, failed runs and parameter sweeps included.

## 1. Dataset

**US Accidents (2016–2023)**, Moosavi et al. – https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents
License CC BY-NC-SA 4.0 – https://creativecommons.org/licenses/by-nc-sa/4.0/
Cite: Moosavi et al. (2019), "A Countrywide Traffic Accident Dataset", arXiv:1906.05409.

- 7.7M rows, 46 columns, ~3 GB → too big for the provenance notebook. We work on a **reproducible sample**.
- Task: **4-class classification of `Severity`** (1 = least, 4 = largest impact on traffic; NOT injury severity).
- Classes are very imbalanced (≈1 % severity 1, ≈80 % severity 2) → stratified splits, macro metrics.

### Sampling (done once, by Ben)
`scripts/sample_us_accidents.py` makes two **nested, severity-stratified, deterministic** samples (50k ⊂ 100k) and a manifest
with SHA-256 checksums of the source and the samples. Same output on every machine.

```
python scripts/sample_us_accidents.py data/US_Accidents_March23.csv notebook/
```
- `data/` holds the 3 GB original → **gitignored**, never commit it.
- `notebook/us_accidents_sample_50k.csv`, `..._100k.csv`, `us_accidents_sample_manifest.json` → **committed**
  (≈20/40 MB, under GitHub's 100 MB limit; CC BY-NC-SA allows sharing with attribution). Gerson does not need the 3 GB file.

**50k or 100k?** Decide by Tue 8 Dec after a first Data Understanding run:
take **100k** unless a full run (incl. a small tuning grid) takes too long on our laptops.
Reason to prefer 100k: ≈130 instead of ≈65 severity-1 rows in a 15 % test set.
Both trial runs stay in `provenance/`; record the decision with `s.note()` in Initial data collection.

## 2. Roles & ownership

Roles kept from Assignments 1/2: **Student A = Gerson Gjoni (12630257)**, **Student B = Ben Barth (12317236)**.
(**To confirm with Gerson.**) Stakeholder IRIs in the notebook: `res:gerson_gjoni`, `res:ben_barth`.

| Section | Responsible (graded) | Interim? |
|---|---|---|
| 1 Business Understanding | A + B together (not assigned) | ✅ |
| 2 Data Understanding | A + B together (not assigned) – split below | ✅ |
| 3 Data Preparation | **B (Ben)** | ✅ |
| 4 Modeling | **A (Gerson)** | – |
| 5 Evaluation | **B (Ben)** | – |
| 6 Deployment, 7 Summary | A + B | – |

Data Understanding split (both review everything):
- **Gerson:** 2a attribute types, units, semantics · 2b statistics + correlations · 2d visual exploration
- **Ben:** 2c data quality (missing values, outliers, plausibility) · 2e sensitive attributes / under-represented groups · 2f risks & bias, expert questions · 2g required preparation actions

Every run: put `s.associatedWith("res:<you>")` in the cell. Each of us must be able to explain every part (review meeting).

## 3. Pipeline (draw exactly this in T4B; names become Python variables)

| # | Box name | Shape | Uses → Produces | Phase | Owner |
|---|---|---|---|---|---|
| – | `US Accidents CSV` | Data (dataset box, no arrow in) | – | – | – |
| 1 | `Data Ingestion` | Process (grey) | US Accidents CSV → `Raw Accidents` | Data understanding | A + B |
| 2 | `Data Cleaning` | Transform | Raw Accidents → `Clean Accidents` | Data preparation | B |
| 3 | `Feature Engineering` | Engineer | Clean Accidents → `Feature Data` | Data preparation | B |
| 4 | `Data Splitting` | Transform | Feature Data → `Train Data`, `Validation Data`, `Test Data` | Data preparation | A (item 4c) |
| 5 | `Hyperparameter Tuning` | Train | Train Data, Validation Data → `Tuning Results` | Modeling | A |
| 6 | `Final Model Training` | Train | Tuning Results, Train Data, Validation Data → `Severity Model` (Model hexagon) | Modeling | A |
| 7 | `Test Evaluation` | Deduce | Severity Model, Test Data → `Test Prediction` | Evaluation | B |
| 8 | `Bias Analysis` | Deduce | Test Prediction → `Bias Report` | Evaluation | B |
| 9 | `Deployment Recommendation` | Process (grey), no output | Bias Report | Deployment | A + B |

Rules: data and process boxes must alternate; no two processes touching; no cycles. Draw the **whole** pipeline now –
later cells can stay empty until January. If we rename/add boxes later: Export → "Keep my code" (manual Step 10).

Business understanding cards (BEAM Annotation → Context card, subtype via the grey label):
Business Objective(s), Technical Objective(s), Success Criteria, Evaluation Metrics (**each needs a threshold**, double-click → Add property),
Risk cards (BEAM Risk) with impact + likelihood. Arrows: Objective/Risk → Success Criteria → Evaluation Metric; Technical → Business Objective.
Content: drafted together on Sun 6 Dec (see §5).

## 4. Repo layout & git rules

```

  (provided PDFs + worked example – do not edit)
  data/                      ← 3 GB original, gitignored
  scripts/sample_us_accidents.py
  us_accidents.boxology      ← T4B drawing (Save after every change, commit)
  notebook/                  ← unzipped T4B export: .ipynb, project .ttl, beam-core.ttl,
                               sample CSVs + manifest, provenance/ (written by the notebook)
```
- The notebook looks for the data file **next to itself** → samples live in `notebook/`; in Initial data collection:
  `s.use_file("us_accidents_sample_100k.csv")` (or 50k).
- **Only one person edits the `.ipynb` at a time** (merge conflicts in notebooks are painful): say "I'm in the notebook" in the chat,
  pull before, commit + push right after. `provenance/` folders never conflict (one folder per run id) – always commit them.
- The T4B drawing lives in the browser of whoever drew it → always Save `.boxology` and commit; the other one uses Open.
- Before committing the notebook, keep it < 5 MB (T4B refuses larger ones for "Keep my code"): Restart Kernel and Clear Outputs if needed.
- ✅ Licenses: code MIT (`LICENSE`), everything else CC BY-NC-SA 4.0 (derived from the dataset) – see `README.md`.
  Recorded in the provenance by the Data Ingestion cell (`REPOSITORY`, `CODE_LICENSE`, `CONTENT_LICENSE` in System setup).

## 5. Timeline to the interim submission

- **Sat 5 Dec (Ben):** ✅ dataset chosen. Register in TUWEL wiki:
  `GR071 12630257 12317236 US_Accidents https://www.kaggle.com/datasets/sobhanmoosavi/us-accidents`.
  Download Kaggle zip → unzip into `data/` → run the sampling script → commit script, manifest, samples, this plan, `.gitignore`. Push.
- **Sat 5 / Sun 6 (both):** Python env from the repo: `conda env create -f environment-dm1.yaml`,
  then `conda activate dm1` before running anything (script, Jupyter). Pull the repo. Read the T4B manual (~30 min).
- **Sun 6 Dec (call, both, ~1.5 h):** agree on Section 1 content: scenario, business objectives + success criteria, data-mining
  goals + success criteria (metrics with thresholds), AI risks + how we avoid them. Ben draws pipeline (§3) + cards in T4B,
  saves `us_accidents.boxology`, commits.
- **Mon 7 Dec (Ben):** Export → CRISP-DM notebook. Form: project name, group number `071`, stakeholders Gerson Gjoni + Ben Barth,
  dataset (box `US Accidents CSV`, name, Kaggle URL, license URL, description), Data profile: row count, missing values, mean, std,
  min, max (keep it small – 46 columns). Unzip into `notebook/`, commit. Run Setup + Initial data collection once → first provenance.
- **Mon 7 – Tue 8 Dec (both):** Data Understanding in the `Data Ingestion` cell, split as in §2. Every finding/interpretation as `s.note()`.
  Tue evening: decide 50k vs 100k.
- **Wed 9 Dec (Ben, Gerson reviews):** Data Preparation – `Data Cleaning` + `Feature Engineering`:
  - remove leakage columns known only after the impact: `End_Time`, `End_Lat`, `End_Lng`, `Distance(mi)`, `Description`; plus `ID`,
    constant columns (`Country`, `Turning_Loop`), handle missing values, fix types, parse `Start_Time`.
  - derived features: hour, weekday, month, rush hour, weekend, night (`Sunrise_Sunset`) …
  - 3b steps considered but not applied (+ why) · 3c options for derived attributes · 3d external data (traffic volumes/AADT,
    road type from OpenStreetMap, holidays, census urban/rural) – all as `s.note()`.
  - Fit imputers/encoders on training data only (do it inside the modeling pipeline later) → note this as a decision.
- **Thu 10 Dec (both):** clean full run (Restart Kernel and Run All). Report Sections 1–3 in the ACM template on Overleaf
  (TU Wien SSO): Gerson writes §1 + §2a/b/d, Ben §2c/e–g + §3. Tables from provenance via SPARQL (manual Step 11), figures from the notebook.
- **Fri 11 Dec:** cross-read, final check, upload `BI2026_gr071_12630257_12317236.zip` (report PDF with the same name, notebook,
  `.boxology`, `provenance/`, sampling script + manifest). Check TUWEL for exactly what the interim upload expects.

## 6. After the interim (overview)
Modeling (Gerson): candidate algorithms + justification, one key hyperparameter + tuning grid, split (stratified 70/15/15, fixed seed;
discuss time dependency), validation comparison + plot, retrain on train+val. Evaluation (Ben): test set, literature SOTA, trivial/random
baselines, per-class + macro/micro metrics, confusion matrix, success criteria check (results cell), bias on a subgroup (state/region,
night vs. day, urban vs. rural). Deployment + Summary together. Deadline Mon 11 Jan 2027.

## 7. Decisions taken (Sat 5 Dec)

- **Sample: 100k** (`SAMPLE_FILE` in System setup). Data Understanding on 100k runs in seconds.
- **Label drift:** severity depends strongly on `Source` and year (Source1 has no severity 1/3 from 2021; Source2 ~1/3 severity 3).
  We keep **all sources and years** (needed for 4 classes), but **`Source` and `year` are NOT model inputs** – kept as analysis
  attributes for per-source/per-year evaluation. Documented in Data Cleaning (3a/3b).
- **Split (Gerson, item 4c):** random **stratified by Severity**, 70/15/15, `random_state=RANDOM_STATE` (42). No temporal split
  (recent years lack severity 3 → no 4-class test set); drift is measured per year instead.
- **Model inputs:** the global `FEATURES` list from Feature Engineering (32 inputs: `NUMERIC_FEATURES`, `BOOLEAN_FEATURES`,
  `CATEGORICAL_FEATURES`). Imputation, encoding and class weights go **inside the model pipeline**, fitted on training data only.
  `ANALYSIS_ATTRIBUTES` (Source, year, region, Sunrise_Sunset, Start_Time) stay in the data for evaluation, never as inputs.
- **Metrics unchanged.** `Recent F1 Drop` = overall test macro-F1 minus macro-F1 on the 2022–2023 test accidents
  (all four classes occur there, via Source2 in 2022). `Regional F1 Gap` uses the `region` column.
