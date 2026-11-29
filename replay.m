% Regenerate the plotted dots of Figure 11b from MATLAB's default random stream.
% Runs in MATLAB and in GNU Octave (Octave needs mt19937_seed5489_state.txt, the state of MATLAB's
% default generator, because Octave's own rng('default') is a different stream).
%
%   rng('default');  u = rand(1, 39700);
%   isso     = 2.000 * u(6901:7050)   - 0.900;    % ISSO method, dots 1-150
%   proposed = 1.564 * u(39551:39700) - 0.882;    % Proposed method, dots 1-150
%
% Compares with the dot heights (degrees) read from the article PDF (CSV next to this file) within
% tol = 2e-4 degrees; 28 dots (not_claimed) are not claimed. The last line printed is the summary.
tol = 2e-4;
if exist('OCTAVE_VERSION', 'builtin')
    rand('state', load('mt19937_seed5489_state.txt'));
else
    rng('default');
end
u = rand(1, 39700);
isso     = 2.000 * u(6901:7050)   - 0.900;
proposed = 1.564 * u(39551:39700) - 0.882;

not_claimed_isso = [2 5 11 15 144 145 146 147 148 150];
not_claimed_prop = [1 2 3 4 5 6 7 8 10 11 141 142 143 146 147 148 149 150];

fid = fopen('Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv', 'r', 'n', 'UTF-8');
fgetl(fid);                                    % header
pub = zeros(2, 150);
while true
    line = fgetl(fid);
    if ~ischar(line), break; end
    f = strsplit(line, ',');
    row = 1 + strcmp(f{1}, 'Proposed method');
    pub(row, str2double(f{2})) = str2double(f{6});
end
fclose(fid);

gen = [isso; proposed];
claimed = true(2, 150);
claimed(1, not_claimed_isso) = false;
claimed(2, not_claimed_prop) = false;
d = abs(pub - gen);
n_claimed = sum(claimed(:));
n_ok = sum(d(claimed) <= tol);
n_unclaimed_within = sum(d(~claimed) <= tol);
printf('largest |published - generated| over the claimed dots: %.2e deg\n', max(d(claimed)));
printf('%d of %d claimed dots reproduced in MATLAB/Octave within %.0e deg; %d of the %d plotted dots are not claimed\n', ...
       n_ok, n_claimed, tol, sum(~claimed(:)), numel(claimed));
if n_ok ~= n_claimed || n_unclaimed_within > 0
    exit(1);
end
