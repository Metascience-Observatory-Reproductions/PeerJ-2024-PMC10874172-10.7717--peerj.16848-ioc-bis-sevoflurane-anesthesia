% Regenerate the numeric columns of the raw-data sheet of Huo et al. (2024), PeerJ 12:e16848
% (Supplemental Information 1) and compare every cell with the published value.
% Runs in MATLAB and in GNU Octave.
%
% In MATLAB the whole recipe is one fresh session (or rng('default')), 108 draws per column:
%
%   rng('default');
%   age     = round(51.27 + 6.84*randn(108,1));
%   bmi     = round(100*(24.58 + 1.63*randn(108,1)))/100;
%   randn(108,1);                                        % not published
%   optime  = round(10*(121.53 + 41.36*randn(108,1)))/10;
%   IoC_T0 ... IoC_T9, then BIS_T0 ... BIS_T9:  round(10*(mean + SD*randn(108,1)))/10
%     with the means and SDs of Tables 1 and 2
%
% MATLAB also checks its randn against matlab_randn_seed0.csv. Octave's rand reproduces MATLAB's
% stream after loading the Mersenne Twister state in mt19937_seed5489_state.txt, but Octave's
% randn uses a different transform, so under Octave the randn values are read from
% matlab_randn_seed0.csv (exported from MATLAB R2026b, Update 1).

e = dlmread('matlab_randn_seed0.csv', ',', 1, 0);
if exist('OCTAVE_VERSION', 'builtin')
  z = e(1:2592, 2);
  src = 'Octave: randn read from matlab_randn_seed0.csv';
else
  rng('default');
  z = randn(2592, 1);
  fprintf('MATLAB randn equals matlab_randn_seed0.csv: %d\n', isequal(z, e(1:2592, 2)));
  src = 'MATLAB: rng(''default''); randn';
end

P = dlmread('IoC_BIS_raw_data.csv', ',', 1, 0);   % number, gender, age, BMI, ASA, type, op time, IoC T0-T9, BIS T0-T9
ioc = [89.91 2.56; 61.55 5.89; 51.63 4.15; 50.08 3.63; 54.89 2.36; 53.29 2.44; 51.68 2.81; 52.38 2.57; 52.45 2.72; 51.88 2.87];
bis = [90.24 2.74; 60.34 4.82; 52.78 3.86; 51.44 2.48; 55.83 2.48; 54.61 2.97; 52.89 3.12; 53.67 2.45; 53.82 2.23; 53.64 2.38];
% name, sheet column, first draw (1-based), mean, SD, decimals
spec = {'age', 3, 1, 51.27, 6.84, 0; 'BMI', 4, 109, 24.58, 1.63, 2; 'operative time', 7, 325, 121.53, 41.36, 1};
for k = 1:10, spec(end+1, :) = {sprintf('IoC T%d', k-1), 7+k, 433+108*(k-1), ioc(k,1), ioc(k,2), 1}; end
for k = 1:10, spec(end+1, :) = {sprintf('BIS T%d', k-1), 17+k, 1513+108*(k-1), bis(k,1), bis(k,2), 1}; end
notclaimed = [3 9 10 12 35 94 98];                % age cells the recipe does not reproduce (README)

ok = 0; n = 0;
for j = 1:size(spec, 1)
  s = spec(j, :);
  g = s{4} + s{5} * z(s{3}:s{3}+107);
  p = P(:, s{2});
  same = round(g * 10^s{6}) == round(p * 10^s{6});
  claimed = true(108, 1);
  if strcmp(s{1}, 'age'), claimed(notclaimed) = false; end
  fprintf('%-16s %3d of %3d cells reproduced\n', s{1}, nnz(same & claimed), nnz(claimed));
  ok = ok + nnz(same & claimed); n = n + nnz(claimed);
end
fprintf('(%s)\n', src);
fprintf('\n%d of %d claimed cells reproduced at the printed precision in MATLAB/Octave (age, BMI, operative time, IoC T0-T9, BIS T0-T9).\n', ok, n);
if ok ~= n
  exit(1);
end
