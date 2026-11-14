"""Regenerate the numeric columns of the raw-data sheet of Huo et al. (2024), PeerJ 12:e16848
(Supplemental Information 1, sheet "Sheet1"), and compare every cell with the published value.

The recipe is MATLAB's default generator (a fresh session, or rng('default')): one stream of
`randn`, drawn in order, 108 values per column, each column "mean + SD * randn" rounded to the
digits the sheet prints. The means and SDs are the ones the paper itself reports (Results,
"Patient demographics", Tables 1 and 2).

    draws 1-108        age                        51.27 + 6.84 * randn      -> whole years
    draws 109-216      BMI (kg/m2)                24.58 + 1.63 * randn      -> 2 decimals
    draws 217-324      (not published)
    draws 325-432      operative time (min)       121.53 + 41.36 * randn    -> 1 decimal
    draws 433-1512     IoC T0 ... T9              Table 1/2 mean + SD       -> 1 decimal
    draws 1513-2592    BIS T0 ... T9              Table 1/2 mean + SD       -> 1 decimal

MATLAB's `randn` (a ziggurat transform of the Mersenne Twister stream) has no NumPy
equivalent, so its first 2,592 values after `rng('default')` are read from
`matlab_randn_seed0.csv` (exported from MATLAB R2026b, Update 1; `replay.m` regenerates them in
MATLAB itself). Everything after that is plain NumPy.

Writes compare.csv (published, generated, diff for each column) and exits non-zero unless every
claimed cell equals the generated value rounded to the printed precision. The 7 age cells that the
recipe does not reproduce are not claimed; they are listed and written to compare.csv.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# (column in IoC_BIS_raw_data.csv, first draw (0-based), mean, SD, decimals)
IOC = [(89.91, 2.56), (61.55, 5.89), (51.63, 4.15), (50.08, 3.63), (54.89, 2.36),
       (53.29, 2.44), (51.68, 2.81), (52.38, 2.57), (52.45, 2.72), (51.88, 2.87)]
BIS = [(90.24, 2.74), (60.34, 4.82), (52.78, 3.86), (51.44, 2.48), (55.83, 2.48),
       (54.61, 2.97), (52.89, 3.12), (53.67, 2.45), (53.82, 2.23), (53.64, 2.38)]
COLUMNS = [('age', 0, 51.27, 6.84, 0),
           ('BMI（kg/m2）', 108, 24.58, 1.63, 2),
           ('operative time（min)', 324, 121.53, 41.36, 1)]
COLUMNS += [(f'IoC T{k}', 432 + 108 * k, m, s, 1) for k, (m, s) in enumerate(IOC)]
COLUMNS += [(f'BIS T{k}', 1512 + 108 * k, m, s, 1) for k, (m, s) in enumerate(BIS)]

# age cells (patient numbers) for which the generated value lies outside the published range
# 39-67 and the printed age is a different one: not reproduced, not claimed (README, "Not explained")
AGE_NOT_CLAIMED = {3, 9, 10, 12, 35, 94, 98}

with open(HERE / 'IoC_BIS_raw_data.csv', newline='', encoding='utf-8') as f:
    rows = list(csv.DictReader(f))
with open(HERE / 'matlab_randn_seed0.csv', newline='', encoding='utf-8') as f:
    randn = np.array([float(r['randn']) for r in list(csv.DictReader(f))])
assert len(rows) == 108 and len(randn) >= 2592

number = [r['number'] for r in rows]
out = {'number': number, 'sheet row': [str(i + 3) for i in range(108)]}
n_claimed = n_ok = 0
per_col, listed = {}, []
for name, start, mean, sd, dp in COLUMNS:
    gen = mean + sd * randn[start:start + 108]
    pub = np.array([float(r[name]) for r in rows])
    # equal at the printed precision: same integer number of units of the last printed digit
    ok = np.rint(gen * 10 ** dp).astype(np.int64) == np.rint(pub * 10 ** dp).astype(np.int64)
    out[f'{name}_published'] = [r[name] for r in rows]
    out[f'{name}_generated'] = [repr(float(g)) for g in gen]
    out[f'{name}_diff'] = ['0' if p == g else f'{p - g:.2e}' for p, g in zip(pub, gen)]
    claimed = np.ones(108, bool)
    if name == 'age':
        claimed = np.array([int(n) not in AGE_NOT_CLAIMED for n in number])
        for i in np.nonzero(~ok)[0]:
            if claimed[i]:
                listed.append(('age', number[i], 'unexpected mismatch'))
        for i in np.nonzero(~claimed)[0]:
            listed.append(('age', number[i], f'published {pub[i]:.0f}, generated {gen[i]:.2f}'))
    per_col[name] = (int((ok & claimed).sum()), int(claimed.sum()))
    n_ok += int((ok & claimed).sum())
    n_claimed += int(claimed.sum())

keys = list(out)
with open(HERE / 'compare.csv', 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(keys)
    for i in range(108):
        w.writerow([out[k][i] for k in keys])

for name, (a, b) in per_col.items():
    print(f'{name:24s} {a:3d} of {b:3d} cells reproduced')
print(f'\nnot claimed ({len(listed)}): ' + '; '.join(f'{c} patient {n}: {t}' for c, n, t in listed))
print(f'\n{n_ok} of {n_claimed} claimed cells reproduced at the printed precision '
      f'(age, BMI, operative time, IoC T0-T9, BIS T0-T9; 108 patients each).')
sys.exit(0 if n_ok == n_claimed else 1)
