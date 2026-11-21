% Regenerate the plotted points of Fig. 7 of Kang & Liu, "Synergistic enhancement of athletic
% performance and psychological resilience through AI-driven personalized exercise regimens
% network", Scientific Reports 16, 22659 (2026), https://doi.org/10.1038/s41598-026-47012-9,
% from MATLAB's rng(42); randn.  Runs in MATLAB and in GNU Octave.
%
%   rng(42);
%   PER (n = 20): z1 = randn(20,1); z2 = randn(20,1);   API = 21.4 + 3.8*z1,  CD-RISC = 18.6 + 2.5*(0.68*z1 + sqrt(1-0.68^2)*z2)
%   STD (n = 19): z1 = randn(19,1); z2 = randn(19,1);   API = 12.0 + 4.5*z1,  CD-RISC =  8.3 + 2.1*(0.68*z1 + sqrt(1-0.68^2)*z2)
%
% STD points 15 and 18 (1-based) are generated but not drawn in the figure.  The published values
% are the points read from the PDF by extract_figure_points.py; their coordinates are stored to
% 0.001 pt, so the tolerance is 0.0002 percentage points (see replay.py).
%
% MATLAB: rng(42); randn is MATLAB's own.  Octave's randn is a different algorithm, so there the same
% Mersenne Twister state (mt19937_seed42_state.txt: 624 words, then a position line) is loaded into
% zig_randn_from_state.m, which rebuilds MATLAB's ziggurat transform.

TOL = 0.0002;
RHO = 0.68;
n = [20 19]; mx = [21.4 12.0]; sx = [3.8 4.5]; my = [18.6 8.3]; sy = [2.5 2.1];
names = {'PER', 'STD'};
drawn = {1:20, [1:14 16 17 19]};            % generated indices that are drawn in the figure

nz = 78;
if exist('OCTAVE_VERSION', 'builtin')
  zall = zig_randn_from_state(nz, 'mt19937_seed42_state.txt');
else
  rng(42);
  zall = randn(nz, 1);
end
printf('first draws: %.4f %.4f %.4f  (rng(42); randn: -0.5382 0.8672 0.9760)\n', zall(1:3));

fid = fopen('Scientific-Reports-2026-PMC13385775-10.1038--s41598-026-47012-9-fig7-scatter-points.csv');
C = textscan(fid, '%s %f %f %f %f %f %f', 'Delimiter', ',', 'HeaderLines', 1);
fclose(fid);
grp = C{1}; pubx = C{6}; puby = C{7};

pos = 0; ok = 0; tot = 0; worst = 0;
for g = 1:2
  z1 = zall(pos + (1:n(g))); pos = pos + n(g);
  z2 = zall(pos + (1:n(g))); pos = pos + n(g);
  api = mx(g) + sx(g) * z1;
  cd = my(g) + sy(g) * (RHO * z1 + sqrt(1 - RHO^2) * z2);
  sel = find(strcmp(grp, names{g}));
  sel = sel(1:numel(drawn{g}));              % the 18th STD square matches no draw (see replay.py)
  dx = pubx(sel) - api(drawn{g});
  dy = puby(sel) - cd(drawn{g});
  ok = ok + sum(abs(dx) <= TOL) + sum(abs(dy) <= TOL);
  tot = tot + 2 * numel(sel);
  worst = max([worst; abs(dx); abs(dy)]);
  printf('%s: %d of %d values within %g percentage points\n', names{g}, sum(abs(dx) <= TOL) + sum(abs(dy) <= TOL), 2 * numel(sel), TOL);
end
printf('largest |published - generated| = %.5f percentage points\n', worst);
printf('\n%d of %d plotted values (Fig. 7, x and y) within %g percentage points of rng(42) randn draws\n', ok, tot, TOL);
