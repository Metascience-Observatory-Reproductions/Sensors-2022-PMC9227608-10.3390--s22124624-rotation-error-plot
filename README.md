# Reproducing data in "A Global Fundamental Matrix Estimation Method of Planar Motion Based on Inlier Updating" with a random number generator

**Summary**

- 272 of the 300 dots plotted in Figure 11b ("Rotation error/(°)" against time, Proposed method and ISSO method) are reproduced to within 0.0002° by one stream of MATLAB's default random-number generator (Mersenne Twister, seed 5489): 140 of 150 ISSO dots and 132 of 150 Proposed dots.
- Recipe: ISSO = `2.000 * rand - 0.900` on draws 6900-7049; Proposed = `1.564 * rand - 0.882` on draws 39550-39699 (0-based).
- The paper presents these values as results of the indoor localization experiment: "In Figure 11b, the average rotation error obtained by the ISSO method is 0.517°; however, the error obtained by the proposed method is 0.362°." It does not say they were simulated.
- The 28 dots that are not reproduced sit almost only at the beginning and end of each series, and 26 of them differ from the generated value by a whole multiple of 0.1°.
- The mean absolute value of the 150 plotted Proposed dots, 0.3625°, equals the paper's 0.362°. The 150 ISSO dots give 0.488°, not 0.517°.

## Paper

Liang Wei and Ju Huo, "A Global Fundamental Matrix Estimation Method of Planar Motion Based on Inlier Updating", *Sensors* 22(12), 4624, 2022. DOI: [10.3390/s22124624](https://doi.org/10.3390/s22124624). Europe PMC: [PMC9227608](https://europepmc.org/article/PMC/PMC9227608).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Table or Dataset

Figure 11b plots the "Rotation error/(°)" of two methods as stem plots against "Time/(s)", 150 dots each (0 to 29.8 s in steps of 0.2 s). The caption reads: "Figure 11. Ground-true value and error of rotation angle. (a) The ground-true value of the rotation angle; (b) Error of rotation angle." Section 5 (Experimental Results and Analysis) describes the experiment: "the proposed method and ISSO method are used to estimate the fundamental matrix between the indoor images. The rotation angle of the camera calculated by the fundamental matrix at different moments is used to verify the accuracy of visual localization. We calculate the camera rotation angle in 30 s with the angle amplitudes rising from 0° to 43°. Figure 11a,b show the ground-true value and error of the rotation angle, respectively. In Figure 11b, the average rotation error obtained by the ISSO method is 0.517°; however, the error obtained by the proposed method is 0.362°."

The article says the synthetic point-correspondence experiments (Tables 1 and 2, Figures 5 and 6) are simulated ("In the simulation test, we generated 300 pairs of corresponding points"). It makes no such statement for Figure 11. The Data Availability Statement reads "Not applicable."

The dots are read from the vector graphics of the article PDF (page 15) by `extract_figure_points.py`: each dot is a filled circle whose centre height is stored as a float32; the y axis is calibrated on its five tick marks (largest tick residual 0.00002°). Each colour has 151 circles; the last one is the legend entry (at about 21.4 s) and is not a data dot. The points are in `Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv`.

## Finding

```matlab
rng('default');                                % Mersenne Twister, seed 5489
u = rand(1, 39700);                            % uniform draws in stream order
isso     = 2.000 * u(6901:7050)   - 0.900;     % ISSO method, dots 1-150: draws 6900-7049 (0-based)
proposed = 1.564 * u(39551:39700) - 0.882;     % Proposed method, dots 1-150: draws 39550-39699
```

- ISSO method: uniform on [-0.900, 1.100); Proposed method: uniform on [-0.882, 0.682). Dot k of a series is the k-th draw of its block.
- Stream positions: the two series use two separate blocks of one stream: 6900 draws come before the ISSO block, and 32,500 draws (7050 to 39549) lie between the two blocks. The paper does not say what the other draws were used for.
- The comparison tolerance is 0.0002°: a dot position in a PDF has no printed digits (float32 coordinates, fitted axis). The largest difference among the reproduced dots is 0.000125° (ISSO) and 0.000108° (Proposed); the next-closest dot differs by 0.1°.
- The paper does not say that the plotted values were simulated.

Run `python replay.py`, which prints: `272 of 272 claimed dots reproduced within 2e-04 deg; 28 of the 300 plotted dots are not claimed (see README, Not explained)`. `octave --no-gui --quiet replay.m` prints `272 of 272 claimed dots reproduced in MATLAB/Octave within 2e-04 deg; 28 of the 300 plotted dots are not claimed`. "Claimed" dots are the 272 listed as reproduced in `replay.py`; the script fails if one of them is outside the tolerance, or if one of the 28 others falls inside it.

The "Generator details" section below (the automatically written kit in `rngdetect_replay_kit/`) reports "0 of 130" for the block the screen flagged. That kit compares raw PDF y coordinates (points) at the rounding step of their float32 storage (about 1e-8), which a position read off a figure never meets; it also covers only the ISSO block (dots 12-143). The comparison here converts to degrees through the axis ticks and uses the stated tolerance of 0.0002°.

## Published vs generated values

Values in degrees, rounded to 4 decimals; `diff` is published − generated, shown as 0.0000 when within the 0.0002° tolerance. Dots 1-3, 10-17 and 140-150 are shown; `compare.csv` has all 150.

<table>
<tr><th rowspan="2">dot</th><th rowspan="2">Time/(s)</th><th colspan="3">ISSO method, Rotation error/(°)</th><th colspan="3">Proposed method, Rotation error/(°)</th></tr>
<tr><th>published</th><th>generated</th><th>diff</th><th>published</th><th>generated</th><th>diff</th></tr>
<tr><td>1</td><td>0.0</td><td>0.1397</td><td>0.1398</td><td>0.0000</td><td>-0.0777</td><td>0.0223</td><td>-0.10</td></tr>
<tr><td>2</td><td>0.2</td><td>0.2326</td><td>0.6326</td><td>-0.40</td><td>-0.1624</td><td>-0.4224</td><td>+0.26</td></tr>
<tr><td>3</td><td>0.4</td><td>-0.2275</td><td>-0.2276</td><td>0.0000</td><td>0.0344</td><td>0.1345</td><td>-0.10</td></tr>
<tr><td>10</td><td>1.8</td><td>-0.4277</td><td>-0.4277</td><td>0.0000</td><td>0.0793</td><td>0.5793</td><td>-0.50</td></tr>
<tr><td>11</td><td>2.0</td><td>0.7435</td><td>1.0436</td><td>-0.30</td><td>-0.6265</td><td>-0.8265</td><td>+0.20</td></tr>
<tr><td>12</td><td>2.2</td><td>0.4977</td><td>0.4978</td><td>0.0000</td><td>0.3368</td><td>0.3368</td><td>0.0000</td></tr>
<tr><td>13</td><td>2.4</td><td>0.4189</td><td>0.4189</td><td>0.0000</td><td>0.2059</td><td>0.2060</td><td>0.0000</td></tr>
<tr><td>14</td><td>2.6</td><td>-0.2478</td><td>-0.2478</td><td>0.0000</td><td>-0.8817</td><td>-0.8816</td><td>0.0000</td></tr>
<tr><td>15</td><td>2.8</td><td>-1.0604</td><td>-0.8604</td><td>-0.20</td><td>-0.1196</td><td>-0.1196</td><td>0.0000</td></tr>
<tr><td>16</td><td>3.0</td><td>0.2410</td><td>0.2409</td><td>0.0000</td><td>-0.4984</td><td>-0.4984</td><td>0.0000</td></tr>
<tr><td>17</td><td>3.2</td><td>-0.8274</td><td>-0.8273</td><td>0.0000</td><td>0.0569</td><td>0.0570</td><td>0.0000</td></tr>
<tr><td>140</td><td>27.8</td><td>-0.5229</td><td>-0.5228</td><td>0.0000</td><td>-0.1948</td><td>-0.1947</td><td>0.0000</td></tr>
<tr><td>141</td><td>28.0</td><td>0.2550</td><td>0.2551</td><td>0.0000</td><td>-0.2235</td><td>-0.5234</td><td>+0.30</td></tr>
<tr><td>142</td><td>28.2</td><td>0.3566</td><td>0.3565</td><td>0.0000</td><td>0.0622</td><td>0.2622</td><td>-0.20</td></tr>
<tr><td>143</td><td>28.4</td><td>-0.1705</td><td>-0.1705</td><td>0.0000</td><td>-0.2252</td><td>-0.6252</td><td>+0.40</td></tr>
<tr><td>144</td><td>28.6</td><td>0.2731</td><td>0.3731</td><td>-0.10</td><td>0.0027</td><td>0.0027</td><td>0.0000</td></tr>
<tr><td>145</td><td>28.8</td><td>0.4826</td><td>0.8826</td><td>-0.40</td><td>0.1430</td><td>0.1430</td><td>0.0000</td></tr>
<tr><td>146</td><td>29.0</td><td>-0.1930</td><td>-0.3930</td><td>+0.20</td><td>-0.2180</td><td>-0.8179</td><td>+0.60</td></tr>
<tr><td>147</td><td>29.2</td><td>-0.1272</td><td>-0.3273</td><td>+0.20</td><td>-0.2227</td><td>-0.6226</td><td>+0.40</td></tr>
<tr><td>148</td><td>29.4</td><td>0.0508</td><td>-0.6492</td><td>+0.70</td><td>-0.2514</td><td>-0.6514</td><td>+0.40</td></tr>
<tr><td>149</td><td>29.6</td><td>0.1572</td><td>0.1571</td><td>0.0000</td><td>0.0337</td><td>0.2337</td><td>-0.20</td></tr>
<tr><td>150</td><td>29.8</td><td>0.2414</td><td>0.7415</td><td>-0.50</td><td>0.0661</td><td>0.4661</td><td>-0.40</td></tr>
</table>


## Figure overlays

Red ring: published dot that the generator reproduces; black `+`: the generated value; grey ring: dot not reproduced.

![Figure 11: 272 of 300 dots reproduced](overlays/figure_11_overlay.png)

Figure 11 of Wei and Huo 2022 (CC BY 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. The y axis is calibrated to 0.00002° and the time axis to 0.0006 s, so the tolerance of 0.0002° is a few times the calibration error and about 0.2% of a dot's diameter.
2. Reproduction is by position: dot k of a series equals the k-th draw of its block. ISSO dots 16-143 and Proposed dots 12-140 are one unbroken run each.
3. The 28 other dots: 10 ISSO dots (2, 5, 11, 15, 144-148, 150) and 18 Proposed dots (1-8, 10, 11, 141-143, 146-150). All differ from the generated value by 0.1° or more. 26 of the 28 differences are whole multiples of 0.1° (to 0.0005°) between -0.5° and +0.7°; the two others are +0.26° (Proposed dot 2) and -0.833° (Proposed dot 4). All but ISSO dot 15 lie among the first 11 or last 10 dots.
4. A rough chance estimate for a value spread uniformly over the width of the map: each dot lands within 0.0002° of its generated value with probability about 2e-4, so 140 and 132 dots at their own positions are about 10^-518 and 10^-474.
5. The mean absolute value of the plotted dots is 0.4884° (ISSO) and 0.3625° (Proposed); the paper gives 0.517° and 0.362°. The Proposed figure matches; the ISSO one does not. The mean absolute value of the generated values is 0.5064° and 0.3985°.
6. The two series are essentially uncorrelated with each other (correlation -0.103), as two separate blocks of draws would be.
7. `rngdetect screen` on the two extracted columns (`screen/screen_result.txt`) reports one block: the ISSO column, dots 12-143, `numpy_legacy:uniform`, seed 5489, stream position 6911, 131 values. It reports no block for the Proposed column; its reproduced run (dots 12-140 at draws 39561-39689, plus dots 9, 144 and 145) was found here by searching for a linear map on the values and then fixing the constants 1.564 and -0.882 from the fit.

## Not explained

- 28 dots (listed in observation 3) are not reproduced. They differ from the aligned draw, mostly by multiples of 0.1°. They could be values changed after generation, a different procedure for the beginning and end of each series, or a different transformation; I could not tell.
- The ISSO average of 0.517° given in the text is not the mean of the plotted ISSO dots (0.488°).
- What the first 6900 draws and the draws between the two blocks were used for.
- Which program produced the figure. The style looks like MATLAB, and the paper does not name its software for this experiment; the stream is the one MATLAB's default generator gives.

## Open checks

- Figure 11a (ground-true value) and Figure 10 (dynamic rotation angle error, page 14) were not reported by the screen, and no further test was made here.
- Whether the authors have an earlier version (thesis, conference paper) containing Figure 11b was not searched.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access PDF figure screen, 2026-11-28).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- The repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC9227608.1/PMC9227608.1.pdf [page 15], y 'p15-fam0' | `np.random.seed(5489)`, then `214.3279822428352 + -78.6916253939905 * np.random.random_sample(7043)` | `rng('default')`, then `214.3279822428352 + -78.6916253939905 * rand(7043, 1)` | 6911–7042 | 0 of 130 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `extract_figure_points.py` | reads the plotted dots and axis ticks from `sources/10.3390--s22124624.pdf` (PyMuPDF); writes the points CSV and `axes.csv` |
| `Sensors-2022-PMC9227608-10.3390--s22124624-rotation-error-plot.csv` | the 300 dots: method, dot, time, PDF coordinates, value in degrees |
| `axes.csv` | tick marks used for the calibration |
| `replay.py` | regenerates the values with NumPy and compares every dot; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same recipe in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for each dot |
| `checks.py` | the supporting observations |
| `make_overlays.py`, `overlays/` | the overlay figure |
| `rngdetect_replay_kit/` | automatically generated kit for the screen's own block (see the note under Finding) |
| `screen/` | input of the `rngdetect screen` run on the two series and its result in words |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python extract_figure_points.py   # needs sources/10.3390--s22124624.pdf
python make_overlays.py
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This research was funded by National Natural Science Foundation of China, grant number 61473100."
