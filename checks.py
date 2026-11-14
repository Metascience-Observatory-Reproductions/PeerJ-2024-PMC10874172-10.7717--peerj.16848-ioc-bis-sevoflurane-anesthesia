"""Consistency checks on the raw-data sheet of Huo et al. (2024), PeerJ 12:e16848, that need no
random-number generator: the paper's summaries recomputed from the sheet, and the sheet checked
against the paper's own inclusion criteria. Each numbered item is quoted in the README.

Reads IoC_BIS_raw_data.csv (Supplemental Information 1, sheet "Sheet1", all 108 rows) and
tables_1_2.csv (Tables 1 and 2 of the article). The generated age values come from the same
recipe as replay.py.
"""
import csv
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent


def read(name):
    with open(HERE / name, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


rows = read('IoC_BIS_raw_data.csv')
tab = read('tables_1_2.csv')


def col(n):
    return np.array([float(r[n]) for r in rows])


I = np.array([col(f'IoC T{k}') for k in range(10)])
B = np.array([col(f'BIS T{k}') for k in range(10)])
age, bmi, opt = col('age'), col('BMI（kg/m2）'), col('operative time（min)')
T = {(r['index'], r['time point']): (float(r['mean']), float(r['SD'])) for r in tab}

print('1. Reported mean +/- SD against the sheet')
text = {'age': (51.27, 6.84, age), 'BMI': (24.58, 1.63, bmi), 'operative time': (121.53, 41.36, opt)}
cols = dict(text)
for k in range(10):
    cols[f'IoC T{k}'] = (*T[('IoC', f'T{k}')], I[k])
    cols[f'BIS T{k}'] = (*T[('BIS', f'T{k}')], B[k])
same_m = same_s = 0
for name, (m, s, x) in cols.items():
    same_m += round(x.mean(), 2) == m
    same_s += round(x.std(ddof=1), 2) == s
print(f'   the sheet\'s own mean equals the reported mean (2 decimals) in {same_m} of {len(cols)} columns, '
      f'the SD in {same_s} of {len(cols)}')
d = [abs(x.mean() - m) for m, s, x in cols.values()]
print(f'   |sample mean - reported mean|: median {np.median(d):.2f}, largest {max(d):.2f} '
      f'({list(cols)[int(np.argmax(d))]})')
print(f'   age: reported 51.27 +/- 6.84, sheet {age.mean():.2f} +/- {age.std(ddof=1):.2f}; '
      f'BMI: reported 24.58 +/- 1.63, sheet {bmi.mean():.2f} +/- {bmi.std(ddof=1):.2f}; '
      f'operative time: reported 121.53 +/- 41.36, sheet {opt.mean():.2f} +/- {opt.std(ddof=1):.2f}')

print('\n2. Counts and ranges against the Results text and the inclusion criteria')
g = [r['gender'] for r in rows]
asa = [r['ASA classification'] for r in rows]
st = [r['Surgical type'] for r in rows]
print(f'   males/females {g.count("male")}/{g.count("female")} (text 19/89); ASA I/II {asa.count("I")}/{asa.count("II")} '
      f'(text 20/88); hysterectomy/cholecystectomy {st.count("hysterectomy")}/{st.count("cholecystectomy")} (text 84/24)')
print(f'   age range in the sheet {age.min():.0f}-{age.max():.0f} (text: 39 to 68); '
      f'inclusion criterion 18-65 years: {int((age > 65).sum())} patients are older than 65')
print(f'   BMI range {bmi.min():.2f}-{bmi.max():.2f} (criterion 18-39); operative time {opt.min():.1f}-{opt.max():.1f} min '
      f'(criterion: estimated duration < 6 h)')
print(f'   largest value in any IoC column {I.max():.1f}, in any BIS column {B.max():.1f}')

print('\n3. Table t values and P values, recomputed')
t_ok = p_ok = 0
for k in range(10):
    (mi, si), (mb, sb) = T[('IoC', f'T{k}')], T[('BIS', f'T{k}')]
    tt, pp = stats.ttest_ind_from_stats(mb, sb, 108, mi, si, 108)
    rep_t = float(next(r for r in tab if r['time point'] == f'T{k}')['t'])
    rep_p = next(r for r in tab if r['time point'] == f'T{k}')['P']
    t_ok += abs(abs(tt) - rep_t) < 0.0005
    p_ok += (rep_p == '<0.001' and pp < 0.001) or (rep_p != '<0.001' and abs(pp - float(rep_p)) < 0.0005)
    ti, pi = stats.ttest_ind(B[k], I[k])
    tp, pp2 = stats.ttest_rel(B[k], I[k])
    print(f'   T{k}: table t {rep_t:.3f} (from the table\'s mean/SD, n = 108: {abs(tt):.3f}); '
          f'from the sheet: independent t {abs(ti):.3f}, paired t {abs(tp):.3f}')
print(f'   the table\'s t is the independent-samples t of its own mean/SD in {t_ok} of 10 time points, P in {p_ok} of 10')

print('\n4. Agreement between the two monitors, patient by patient')
r_same = [np.corrcoef(I[k], B[k])[0, 1] for k in range(10)]
print(f'   Pearson r between IoC and BIS at the same time point, per time point: {min(r_same):.2f} to {max(r_same):.2f} '
      f'(mean {np.mean(r_same):.2f})')
M = np.vstack([age, bmi, opt, I, B])
names = ['age', 'BMI', 'operative time'] + [f'IoC T{k}' for k in range(10)] + [f'BIS T{k}' for k in range(10)]
C = np.corrcoef(M)
iu = np.triu_indices(len(M), 1)
big = np.argmax(np.abs(C[iu]))
print(f'   largest |r| among all {len(iu[0])} pairs of the 23 numeric columns: {abs(C[iu][big]):.2f} '
      f'({names[iu[0][big]]} vs {names[iu[1][big]]}); {int((np.abs(C[iu]) > 0.5).sum())} pairs exceed 0.5')
r_t = [np.corrcoef(I[k], I[k + 1])[0, 1] for k in range(9)]
print(f'   r between consecutive IoC time points (T0-T1, ..., T8-T9): {min(r_t):.2f} to {max(r_t):.2f}')

print('\n5. Bland-Altman figures (BIS - IoC)')
for label, ks, rep in (('induction, T0-T3', range(0, 4), 'paper: mean difference 1.3, LOA -53.4 to 56.0, P = 0.628'),
                       ('maintenance to recovery, T4-T9', range(4, 10), 'paper: mean difference 0.3, LOA -10.8 to 11.4, P = 0.604')):
    dd = np.concatenate([B[k] - I[k] for k in ks])
    m, s = dd.mean(), dd.std(ddof=1)
    p = stats.ttest_1samp(dd, 0).pvalue
    print(f'   {label}: {len(dd)} pairs, mean difference {m:.2f}, LOA {m - 1.96 * s:.1f} to {m + 1.96 * s:.1f}, '
          f'one-sample t-test P = {p:.3g}   [{rep}]')
sd_each = [(B[k] - I[k]).std(ddof=1) for k in range(10)]
print(f'   SD of the paired differences per time point: {min(sd_each):.1f} to {max(sd_each):.1f}; '
      f'LOA of -53.4 to 56.0 needs an SD of {(56.0 + 53.4) / 2 / 1.96:.1f}')

print('\n6. ROC analysis')


def auc(pos, neg):
    return float(np.mean([(p > q) + 0.5 * (p == q) for p in pos for q in neg]))


for idx, X in (('BIS', B), ('IoC', I)):
    print(f'   {idx}: AUC of T0 vs T1 {auc(X[0], X[1]):.3f}; AUC of T9 vs T8 {auc(X[9], X[8]):.3f}')
print('   reported: loss of consciousness AUC 0.967 (BIS), 0.959 (IoC); recovery 0.995 (BIS), 0.963 (IoC)')
for pct in (88.10, 92.16, 79.55, 95.45, 92.86, 86.36):
    den = sorted({n for n in range(1, 109) for k in range(n + 1) if round(100 * k / n, 2) == pct})
    print(f'   reported {pct:.2f}% = k/n for n in {den[:4]}{"..." if len(den) > 4 else ""} (n <= 108)')
print('   the sheet has 108 patients at each time point; the paper does not say which time points or '
      'patients enter the ROC analysis')

print('\n7. Age cells the recipe does not reproduce (see replay.py)')
rn = np.loadtxt(HERE / 'matlab_randn_seed0.csv', delimiter=',', skiprows=1)[:, 1]
gen = 51.27 + 6.84 * rn[:108]
bad = np.nonzero(np.rint(gen) != age)[0]
for i in bad:
    print(f'   patient {i + 1}: published {age[i]:.0f}, generated {gen[i]:.2f}')
good = np.setdiff1d(np.arange(108), bad)
print(f'   generated age of the {len(good)} reproduced patients: {gen[good].min():.2f} to {gen[good].max():.2f}; '
      f'of the {len(bad)} others: {[round(float(v), 1) for v in sorted(gen[bad])]}')
print(f'   published age of those {len(bad)}: {[int(v) for v in sorted(age[bad])]}')

print('\n8. Categorical columns and the unpublished stream segment (draws 217-324)')
# The 108 draws between BMI and operative time are not published as a column. Test whether gender,
# ASA class or surgical type is a threshold of those draws (or of any other 108-draw window of the
# stream used here), by the rank-sum AUC of the indicator against the draws. Under no relation the
# AUC is 0.5 with SD sqrt((n1+n2+1)/(12 n1 n2)).
ind = {'male': np.array([r['gender'] == 'male' for r in rows]),
       'ASA II': np.array([r['ASA classification'] == 'II' for r in rows]),
       'cholecystectomy': np.array([r['Surgical type'] == 'cholecystectomy' for r in rows])}
for nm, p in ind.items():
    n1, n2 = int(p.sum()), int((~p).sum())
    sd0 = np.sqrt((n1 + n2 + 1) / (12 * n1 * n2))
    zs = []
    for s in range(0, 2592, 108):
        w = rn[s:s + 108]
        a = float(np.mean(w[p][:, None] > w[~p][None, :]))
        zs.append((a - 0.5) / sd0)
    j = int(np.argmax(np.abs(zs)))
    print(f'   {nm} ({n1} vs {n2}): in the unpublished window (draws 217-324) z = {zs[2]:+.2f}; '
          f'largest |z| over the 24 windows {abs(zs[j]):.2f} (draws {108 * j + 1}-{108 * j + 108}); a threshold relation would give z of about 7 (a perfect threshold)')
