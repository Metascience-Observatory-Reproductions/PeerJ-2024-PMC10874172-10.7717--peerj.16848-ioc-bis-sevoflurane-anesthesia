# Reproducing data in "Consistency analysis of consciousness index and bispectral index in monitoring the depth of sevoflurane anesthesia in laparoscopic surgery" with a random number generator

**Summary**

- 2,477 cells of the raw-data sheet (Supplemental Information 1, "Sheet1") are reproduced exactly, at the printed precision, by one stream of MATLAB's default generator (`rng('default'); randn`): age (101 of 108 patients), BMI, operative time, and the IoC and BIS values at T0–T9 (108 patients each).
- Each column is `mean + SD * randn(108,1)` with the mean and SD the paper itself reports (Results text, Tables 1 and 2), drawn in sheet order from one seed.
- The paper presents the sheet as the "raw data" of 108 anaesthetised patients and does not mention simulation or random generation.
- The sheet's own means and SDs differ from the reported ones (they equal them in 0 of 23 columns), the table's t and P values follow from the reported means and SDs rather than from the sheet, and the Bland-Altman and ROC results cannot be recomputed from the sheet.

## Paper

Miao Huo, Qian Zhang, Xingxing Zheng, Hui Wang, Ning Bai, Ruifen Xu, Ziyu Zhao. "Consistency analysis of consciousness index and bispectral index in monitoring the depth of sevoflurane anesthesia in laparoscopic surgery". *PeerJ* 12:e16848 (2024). DOI: [10.7717/peerj.16848](https://doi.org/10.7717/peerj.16848). Europe PMC: [PMC10874172](https://europepmc.org/article/PMC/PMC10874172).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Supplemental Information 1 ("Raw Data", `peerj-12-16848-s001.xlsx`) has one sheet of data: 108 rows (sheet rows 3–110), one per patient, with `number`, `gender`, `age`, `BMI（kg/m2）`, `ASA classification`, `Surgical type`, `operative time（min)`, then IoC and BIS at T0–T9. `IoC_BIS_raw_data.csv` is a transcription of it. Tables 1 and 2 give mean ± SD, t and P for IoC and BIS at each time point (`tables_1_2.csv`).

What the paper says about the data:

- Methods: "The study population consisted of 108 patients who experienced elective whole-body anesthesia procedures within the timeframe of April 2020 to June 2023 at our hospital."
- Methods: "Simultaneously, a domestically developed anesthesia depth monitoring device (Angel-6000D) and a BIS monitor were utilized in parallel to monitor IoC and BIS, respectively."
- Results, Patient demographics: "The patients’ ages ranged from 39 to 68 years, with a mean age of (51.27 ± 6.84) years. The body mass index (BMI) was (24.58 ± 1.63)" and "The mean surgical duration was 121.53 ± 41.36 min."
- Data availability: "The raw data is available in the Supplemental Files."
- Statistical analysis: "Statistical analysis was conducted using SPSS version 22.0 software." No other software is named.

## Finding

The values equal this MATLAB recipe, with the means and SDs printed in the paper:

```matlab
rng('default');                                   % Mersenne Twister, seed 5489
age    = round(51.27 + 6.84*randn(108,1));        % draws 1-108
bmi    = round(100*(24.58 + 1.63*randn(108,1)))/100;   % draws 109-216
randn(108,1);                                     % draws 217-324: no published column
optime = round(10*(121.53 + 41.36*randn(108,1)))/10;   % draws 325-432
% then IoC T0..T9, followed by BIS T0..T9, each round(10*(mean + SD*randn(108,1)))/10
% with the means and SDs of Tables 1 and 2: draws 433-1512 (IoC), 1513-2592 (BIS)
```

- One stream, drawn in the order age, BMI, (skipped block), operative time, IoC T0–T9, BIS T0–T9; 2,592 draws in all.
- Age is printed as whole years, BMI to 2 decimals, everything else to 1 decimal. The cell equals the generated value rounded to that precision.
- 22 columns reproduce for all 108 patients. Age reproduces for 101 patients; 7 age cells do not (see "Not explained").
- The means and SDs are those reported in the paper for the whole cohort, so the reported summaries are the generator's parameters; the sheet's own summaries differ (observation 1).
- The paper does not say the values were simulated or randomly generated.

Run `python replay.py`. It prints `2477 of 2477 claimed cells reproduced at the printed precision (age, BMI, operative time, IoC T0-T9, BIS T0-T9; 108 patients each).` and writes `compare.csv`. `octave --no-gui --quiet replay.m` prints the same count.

MATLAB's `randn` uses a ziggurat transform that has no NumPy equivalent. `matlab_randn_seed0.csv` holds the first 2,592 `randn` values after `rng('default')`, exported from MATLAB R2026b Update 1; `replay.py` reads them and does the rest in plain NumPy. In MATLAB, `replay.m` regenerates them itself and checks them against the file.

## Published vs generated values

First three and last three patients of 108 (patient number, with sheet row in brackets; published as printed, generated rounded as printed). All 108 rows and all columns, with the exact generated values and differences, are in `compare.csv`.

<table>
<tr><th rowspan="2">patient (sheet row)</th><th colspan="2">age</th><th colspan="2">BMI（kg/m2）</th><th colspan="2">operative time（min)</th><th colspan="2">IoC T0</th><th colspan="2">IoC T1</th><th colspan="2">IoC T9</th><th colspan="2">BIS T0</th><th colspan="2">BIS T1</th><th colspan="2">BIS T9</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>1 (3)</td><td>55</td><td>55</td><td>27.37</td><td>27.37</td><td>134</td><td>134.0</td><td>91.4</td><td>91.4</td><td>66.8</td><td>66.8</td><td>45.5</td><td>45.5</td><td>88.9</td><td>88.9</td><td>58.4</td><td>58.4</td><td>51.4</td><td>51.4</td></tr>
<tr><td>2 (4)</td><td>64</td><td>64</td><td>24.26</td><td>24.26</td><td>138.1</td><td>138.1</td><td>91.4</td><td>91.4</td><td>59.8</td><td>59.8</td><td>53.2</td><td>53.2</td><td>91.4</td><td>91.4</td><td>49.9</td><td>49.9</td><td>51.4</td><td>51.4</td></tr>
<tr><td>3 (5)</td><td>41</td><td>36</td><td>21.09</td><td>21.09</td><td>83.1</td><td>83.1</td><td>84.3</td><td>84.3</td><td>67.6</td><td>67.6</td><td>51.9</td><td>51.9</td><td>93.2</td><td>93.2</td><td>54.6</td><td>54.6</td><td>57.9</td><td>57.9</td></tr>
<tr><td colspan="19">…</td></tr>
<tr><td>106 (108)</td><td>47</td><td>47</td><td>23.79</td><td>23.79</td><td>91.6</td><td>91.6</td><td>93.3</td><td>93.3</td><td>62.2</td><td>62.2</td><td>54</td><td>54.0</td><td>94.6</td><td>94.6</td><td>58.7</td><td>58.7</td><td>53</td><td>53.0</td></tr>
<tr><td>107 (109)</td><td>55</td><td>55</td><td>23.42</td><td>23.42</td><td>143.3</td><td>143.3</td><td>88.8</td><td>88.8</td><td>66.2</td><td>66.2</td><td>56.7</td><td>56.7</td><td>91.7</td><td>91.7</td><td>68.1</td><td>68.1</td><td>53.4</td><td>53.4</td></tr>
<tr><td>108 (110)</td><td>56</td><td>56</td><td>22.67</td><td>22.67</td><td>110.8</td><td>110.8</td><td>89.6</td><td>89.6</td><td>61.5</td><td>61.5</td><td>50.8</td><td>50.8</td><td>91</td><td>91.0</td><td>60.1</td><td>60.1</td><td>50.2</td><td>50.2</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Reported summaries against the sheet.** The sheet's mean equals the reported mean (2 decimals) in 0 of 23 columns and its SD equals the reported SD in 1 of 23. The median absolute difference in means is 0.22, the largest 1.55 (operative time). Age: reported 51.27 ± 6.84, sheet 51.96 ± 6.87. BMI: reported 24.58 ± 1.63, sheet 24.43 ± 1.62. Operative time: reported 121.53 ± 41.36, sheet 119.98 ± 38.94.
2. **Counts and ranges.** Males/females 19/89, ASA I/II 20/88 and hysterectomy/cholecystectomy 84/24 equal the Results text. The sheet's age range is 39–67 (text: 39 to 68). The inclusion criterion is "The age is between 18 and 65 years old"; 3 patients in the sheet are older than 65. BMI ranges 20.78–29.32 and operative time 18.3–221.8 min.
3. **Table t and P values.** In 10 of 10 time points the table's t is the independent-samples t computed from the table's own mean ± SD with n = 108, and P agrees in 10 of 10. The t values computed from the sheet differ, for example T3: table 3.215, sheet 4.836; T5: table 3.569, sheet 2.341.
4. **No patient-level agreement between the monitors.** IoC and BIS were recorded in parallel on the same patients, but the Pearson r between them at the same time point ranges from −0.15 to 0.11 (mean −0.04). Among all 253 pairs of the 23 numeric columns the largest |r| is 0.37, and no pair exceeds 0.5. Consecutive IoC time points correlate between −0.16 and 0.17.
5. **Bland-Altman figures.** From the sheet (BIS − IoC), T0–T3: mean difference 0.63, limits of agreement −10.4 to 11.7, P = 0.0196; paper: 1.3, −53.4 to 56.0, P = 0.628. T4–T9: sheet 1.23, −6.3 to 8.8, P = 3.1e-15; paper: 0.3, −10.8 to 11.4, P = 0.604. The paper's limits for T0–T3 need an SD of the differences of 27.9; the sheet's per-time-point SDs are 2.9 to 7.5.
6. **ROC analysis.** The sheet gives AUC 1.000 for T0 vs T1 (BIS and IoC) and 0.486 / 0.366 for T9 vs T8; the paper reports 0.967 / 0.959 (loss of consciousness) and 0.995 / 0.963 (recovery). The paper does not say which time points or patients enter the ROC analysis, so this is not a like-for-like test.
7. **Age cells not reproduced.** See "Not explained".
8. **Categorical columns.** Gender, ASA class and surgical type are not thresholds of the unpublished block (draws 217–324) or of any other 108-draw window: the largest |z| of a rank-sum test is 2.5, where a threshold relation would give about 7.

## Not explained

- **7 age cells** (patients 3, 9, 10, 12, 35, 94, 98). Published 41, 67, 65, 66, 40, 63, 39; generated 35.82, 75.75, 70.21, 72.03, 31.13, 68.95, 38.05. All 7 published ages lie inside the sheet's range of 39–67, while the generated values lie outside it (or, for patient 98, just under 39). A manual edit or a redraw of out-of-range values would fit; the data do not show which. The 101 other ages reproduce.
- **Draws 217–324**: 108 draws of the stream sit between BMI and operative time with no published column (observation 8 rules out gender, ASA and surgical type). It may be a column that was not published.
- **Categorical columns** (gender, ASA, surgical type) and the patient numbers: no generator relation found; the screen of these columns (`screen/`) found only the age blocks.
- **Tables 1 and 2, Bland-Altman and ROC results**: reported summaries follow from the reported means and SDs (observation 3), not from the sheet (observations 5, 6).

## Open checks

- `replay.m` was run under Octave only (reading the exported `randn` values); its MATLAB branch, which regenerates `randn` and compares it with the file, has not been run in this review.
- Figures 1–3 (Bland-Altman and ROC plots) were not digitised, so whether they are plotted from the sheet is untested.
- No earlier version (thesis, preprint, conference paper) by the authors was searched for.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-13).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

## Technical notes

- MATLAB's `rng('default')` is the Mersenne Twister seeded with 5489. `randn` fills `randn(108,1)` calls consecutively, so each column is a contiguous block of one stream; positions above are 1-based draw numbers, and the screen reported them 0-based (BMI at 108–215, operative time at 324–431, BIS T9 at 2484–2591).
- The generator found by the screen is `matlab:normal`, seed 0 (equal to seed 5489 for the Mersenne Twister).
- Rounding is to the nearest unit of the last printed digit. Ages are whole years, so for age the tolerance is half a year.
- `compare.csv` has `published`, `generated` (exact, `repr(float)`) and `diff` per column.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | peerj-12-16848-s001.xlsx [Sheet1], column 'BMI（kg/m2）' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 108–215 | — of 108 |
| F1B2 | peerj-12-16848-s001.xlsx [Sheet1], column 'operative time（min)' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 324–431 | — of 108 |
| F1B3 | peerj-12-16848-s001.xlsx [Sheet1], column 'IoC' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 432–539 | — of 108 |
| F1B4 | peerj-12-16848-s001.xlsx [Sheet1], column 'T1' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 540–647 | — of 108 |
| F1B5 | peerj-12-16848-s001.xlsx [Sheet1], column 'T2' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 648–755 | — of 108 |
| F1B6 | peerj-12-16848-s001.xlsx [Sheet1], column 'T3' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 756–863 | — of 108 |
| F1B7 | peerj-12-16848-s001.xlsx [Sheet1], column 'T4' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 864–971 | — of 108 |
| F1B8 | peerj-12-16848-s001.xlsx [Sheet1], column 'T5' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 972–1079 | — of 108 |
| F1B9 | peerj-12-16848-s001.xlsx [Sheet1], column 'T6' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1080–1187 | — of 108 |
| F1B10 | peerj-12-16848-s001.xlsx [Sheet1], column 'T7' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1188–1295 | — of 108 |
| F1B11 | peerj-12-16848-s001.xlsx [Sheet1], column 'T8' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1296–1403 | — of 108 |
| F1B12 | peerj-12-16848-s001.xlsx [Sheet1], column 'T9' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1404–1511 | — of 108 |
| F1B13 | peerj-12-16848-s001.xlsx [Sheet1], column 'BIS' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1512–1619 | — of 108 |
| F1B14 | peerj-12-16848-s001.xlsx [Sheet1], column 'T1' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1620–1727 | — of 108 |
| F1B15 | peerj-12-16848-s001.xlsx [Sheet1], column 'T2' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1728–1835 | — of 108 |
| F1B16 | peerj-12-16848-s001.xlsx [Sheet1], column 'T3' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1836–1943 | — of 108 |
| F1B17 | peerj-12-16848-s001.xlsx [Sheet1], column 'T4' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 1944–2051 | — of 108 |
| F1B18 | peerj-12-16848-s001.xlsx [Sheet1], column 'T5' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2052–2159 | — of 108 |
| F1B19 | peerj-12-16848-s001.xlsx [Sheet1], column 'T6' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2160–2267 | — of 108 |
| F1B20 | peerj-12-16848-s001.xlsx [Sheet1], column 'T7' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2268–2375 | — of 108 |
| F1B21 | peerj-12-16848-s001.xlsx [Sheet1], column 'T8' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2376–2483 | — of 108 |
| F1B22 | peerj-12-16848-s001.xlsx [Sheet1], column 'T9' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 2484–2591 | — of 108 |
| F1B23 | peerj-12-16848-s001.xlsx [Sheet1], column 'age' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 35–92 | — of 58 |
| F1B24 | peerj-12-16848-s001.xlsx [Sheet1], column 'age' | `matlab:normal`, seed 0: not replayed by the kit (matlab streams need matlab itself) | — | 12–33 | — of 22 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **Normal draws** count standard-normal values (NumPy's legacy polar method, generated in pairs).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `IoC_BIS_raw_data.csv` | transcription of Supplemental Information 1, "Sheet1" (108 patients) |
| `tables_1_2.csv` | Tables 1 and 2 of the article |
| `matlab_randn_seed0.csv` | first 2,592 MATLAB `randn` values after `rng('default')` |
| `replay.py` | regenerates the columns with NumPy, compares every cell, writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `checks.py` | consistency checks that need no generator |
| `compare.csv` | published, generated and diff per cell |
| `screen/` | input and output of the `rngdetect screen` run on the categorical columns |
| `requirements.txt` | `numpy`, `scipy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (funding statement). "The authors received no funding for this work."
