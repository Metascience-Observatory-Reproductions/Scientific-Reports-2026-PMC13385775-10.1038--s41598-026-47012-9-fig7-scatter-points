# Reproducing data in "Synergistic enhancement of athletic performance and psychological resilience through AI-driven personalized exercise regimens network" with a random number generator

**Summary**
- 74 values are reproduced: the API and CD-RISC percentage improvements of 37 of the 38 points plotted in Fig. 7 (page 14 of the article PDF), 20 blue PER circles and 17 orange STD squares. The values were read from the figure's vector graphics.
- Recipe: MATLAB `rng(42)`, then `randn`. API = mean + SD x z1; CD-RISC = mean + SD x (0.68 z1 + sqrt(1 - 0.68^2) z2). The means and SDs are the "Mean change (%)" values of Tables 5 and 6, and 0.68 is the correlation the text reports.
- The paper presents the points as "individual percentage improvements" of participants in a randomized controlled trial. It does not say they were simulated.
- Supporting observations: the paper's reported group means and SDs equal the recipe's parameters rather than the statistics of the plotted points, and 300 other seeds reproduce none of the points.

## Paper

Huayang Kang, Yu Liu. "Synergistic enhancement of athletic performance and psychological resilience through AI-driven personalized exercise regimens network". *Scientific Reports* 16, article 22659 (2026). DOI: [10.1038/s41598-026-47012-9](https://doi.org/10.1038/s41598-026-47012-9). Europe PMC: [PMC13385775](https://europepmc.org/article/PMC/PMC13385775).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Dataset

Fig. 7 is a scatter plot with marginal histograms. Its caption reads: "Scatter plot showing the correlation between individual percentage improvements in API and CD-RISC for participants in the PER (blue circles) and STD (orange squares) groups." The Results ("Synergistic relationship between performance and resilience") say: "we analyzed the correlation between the percentage improvements in API and CD-RISC for all 40 participants in the two training groups", reporting "r(38)=0.68,p<0.0001", and "In Fig. 7, the solid line represents the linear regression fit for all 40 data points". The Methods describe "a 12-week, parallel-group, randomized controlled trial" and the data availability statement says: "The datasets generated and analysed during the current study are not publicly available due to privacy and ethical restrictions on participant data but are available from the corresponding author on reasonable request." The Methods name simulation only for the DFAM model and the ablation study ("DFAM simulations were run in MATLAB"); none of the text says the plotted trial points were generated.

## Finding

The recipe below, in MATLAB (the language of the paper's DFAM simulations), is the complete program. Its draws, in stream order, are the plotted points.

```matlab
rng(42);                                   % Mersenne Twister, seed 42
rho = 0.68;
n  = [20 19];                              % PER, STD
mx = [21.4 12.0];  sx = [3.8 4.5];         % API % improvement: mean, SD
my = [18.6  8.3];  sy = [2.5 2.1];         % CD-RISC % improvement: mean, SD
api = cell(1, 2);  cdrisc = cell(1, 2);
for g = 1:2
  z1 = randn(n(g), 1);                     % PER: draws 0-19,  STD: draws 40-58
  z2 = randn(n(g), 1);                     % PER: draws 20-39, STD: draws 59-77
  api{g}    = mx(g) + sx(g) * z1;
  cdrisc{g} = my(g) + sy(g) * (rho * z1 + sqrt(1 - rho^2) * z2);
end
std_drawn = [1:14 16 17 19];               % STD points 15 and 18 are generated but not drawn in Fig. 7
disp([api{1}, cdrisc{1}]);
disp([api{2}(std_drawn), cdrisc{2}(std_drawn)]);
```

- **Distributions.** Standard normal draws z1 (API) and z2 (an independent draw), mixed so that CD-RISC has SD 2.5 (PER) or 2.1 (STD) and correlation 0.68 with API.
- **Stream positions** (0-based, MATLAB `randn`): PER z1 0-19 and z2 20-39; STD z1 40-58 and z2 59-77. Two other values per group follow the same recipe but are not drawn.
- **Constants.** API 21.4 + 3.8 z1 (PER) and 12.0 + 4.5 z1 (STD); CD-RISC 18.6 and 8.3 with SDs 2.5 and 2.1. Tables 5 and 6 give "+ 21.4 ± 3.8", "+ 12.0 ± 4.5", "+ 18.6 ± 2.5", "+ 8.3 ± 2.1" as the mean change of each group.
- **Not stated by the paper.** The paper does not say the plotted values were simulated or generated.
- **Precision.** A dot in a PDF has no printed digits. Its position is stored to 0.001 pt (about 0.00014 percentage points), so `replay.py` accepts a difference of 0.0002 percentage points. The largest difference is 0.00008. This is why the automatic replay kit below reports "0 of 30 reproduced": it used a rounding step of 1e-8.

Run `python replay.py`; it ends with `74 of 74 plotted values (Fig. 7, x and y) within 0.0002 percentage points of rng(42) randn draws`. `octave --no-gui --quiet replay.m` prints the same line.

## Published vs generated values

Published values are the points' positions read from the PDF and converted with the axis ticks. All 38 rows are in `compare.csv`.

<table>
<tr><th rowspan="2">group</th><th rowspan="2">point</th><th rowspan="2">stream positions (z1, z2)</th><th colspan="2">API % improvement</th><th colspan="2">CD-RISC % improvement</th></tr>
<tr><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
<tr><td>PER</td><td>1</td><td>0, 20</td><td>19.355</td><td>19.355</td><td>16.935</td><td>16.935</td></tr>
<tr><td>PER</td><td>2</td><td>1, 21</td><td>24.695</td><td>24.695</td><td>17.725</td><td>17.725</td></tr>
<tr><td>PER</td><td>3</td><td>2, 22</td><td>25.109</td><td>25.109</td><td>19.737</td><td>19.737</td></tr>
<tr><td>PER</td><td>4</td><td>3, 23</td><td>22.682</td><td>22.682</td><td>19.055</td><td>19.055</td></tr>
<tr><td>PER</td><td colspan="6">points 5-16: see compare.csv</td></tr>
<tr><td>PER</td><td>17</td><td>16, 36</td><td>21.454</td><td>21.454</td><td>17.052</td><td>17.052</td></tr>
<tr><td>PER</td><td>18</td><td>17, 37</td><td>21.174</td><td>21.174</td><td>19.229</td><td>19.229</td></tr>
<tr><td>PER</td><td>19</td><td>18, 38</td><td>18.888</td><td>18.888</td><td>17.064</td><td>17.064</td></tr>
<tr><td>PER</td><td>20</td><td>19, 39</td><td>22.563</td><td>22.563</td><td>16.710</td><td>16.710</td></tr>
<tr><td>STD</td><td>1</td><td>40, 59</td><td>11.902</td><td>11.902</td><td>7.574</td><td>7.574</td></tr>
<tr><td>STD</td><td>2</td><td>41, 60</td><td>8.040</td><td>8.040</td><td>5.909</td><td>5.909</td></tr>
<tr><td>STD</td><td>3</td><td>42, 61</td><td>16.989</td><td>16.989</td><td>11.600</td><td>11.599</td></tr>
<tr><td>STD</td><td>4</td><td>43, 62</td><td>9.911</td><td>9.911</td><td>6.323</td><td>6.323</td></tr>
<tr><td>STD</td><td colspan="6">points 5-14: see compare.csv</td></tr>
<tr><td>STD</td><td>15</td><td>55, 74</td><td>5.827</td><td>5.827</td><td>2.857</td><td>2.857</td></tr>
<tr><td>STD</td><td>16</td><td>56, 75</td><td>7.687</td><td>7.687</td><td>6.140</td><td>6.140</td></tr>
<tr><td>STD</td><td>17</td><td>58, 77</td><td>8.388</td><td>8.388</td><td>9.738</td><td>9.738</td></tr>
<tr><td>STD</td><td>18</td><td>no draw matches</td><td>21.715</td><td>–</td><td>7.868</td><td>–</td></tr>
</table>

## Figure overlays

Red ring: published point the generator reproduces; black `+`: the generated value (both coordinates); grey ring: plotted point not reproduced; grey `+`: generated point not drawn.

![Figure 7: 37 of 38 points reproduced](overlays/figure_7_overlay.png)

Figure 7 of Kang et al. 2026 (CC BY-NC-ND 4.0), with markers added.

![Figure 7: PER group, 20 of 20 points reproduced](overlays/figure_7_zoom_per.png)

Close-up of Figure 7 of Kang et al. 2026 (CC BY-NC-ND 4.0), with markers added.

## Supporting observations (`python checks.py`)

1. **Axis calibration.** Eight x ticks and seven y ticks fit to 0.00007 percentage points.
2. **Group summaries.** The reported means and SDs equal the recipe's parameters. The 20 PER draws have mean 21.67 and SD 3.45 (reported 21.4 ± 3.8), and the 18 plotted STD points have mean 13.35 and SD 4.98 (reported 12.0 ± 4.5). The reported 95% CIs of Tables 5 and 6 follow from the reported mean, SD and n = 20.
3. **Null test.** The same recipe with seeds 0-300 reproduces 37 points for seed 42 and 0 for every other seed.
4. **Correlation.** The correlation parameter 0.68 equals the "r(38)=0.68" of the text. The plotted points have r = 0.857 (all 38) or 0.896 (the 37 reproduced), against the figure's own box "Pearson r = 0.872".
5. **Other figures.** The 44 marker groups of 8 or more on pages 11, 15, 16 and 19 were tested against every window of 600 `rng(42)` draws; the best |r| is 0.955 (8 markers), far from a copy (1.000).

## Not explained

- **The 18th STD square** (API 21.715, CD-RISC 7.868, drawn last with a pale fill) matches no draw of the recipe, with either mean and SD, in the first 600 draws.
- **Two generated STD points are not drawn:** stream index 14 (API 16.704, CD-RISC 11.239) and 17 (API -0.010, CD-RISC 1.425; the x axis starts at 0). Why index 14 is absent is unknown.
- **Counts.** The legend says n = 19 for STD, the tables n = 20 per group, the text "all 40 participants", and the figure box t(37). The figure shows 20 + 18 points.
- **Figure box.** Its r = 0.872, R^2 = 0.761, partial r = 0.758, "y = 0.80x + -0.29" and t(37) = 5.92 and 11.57 are not exactly the values computed from the plotted points (r = 0.857; Welch t = 5.93 and 11.92; line y = 0.82x -0.75).
- **How the values entered the paper** is not established. A code step that draws a simulated cohort and plots it, an illustration left in place of measured data, and other explanations are all possible.

## Open checks

- Whether the corresponding author's data, if provided, equal the plotted points.
- Whether the other figures with plotted markers and the control group (Tables 5 and 6: "+ 2.2 ± 1.5", "+ 1.1 ± 1.3") use later `rng(42)` draws after position 77 under a transformation not tried here.

## Technical notes

MATLAB's `randn` uses a 256-layer ziggurat on the Mersenne Twister; `replay.py` rebuilds it from the raw 32-bit words of NumPy's `RandomState(42)` (two words per attempt, extra words for wedge and tail attempts), so stream positions are positions in the `randn` sequence, not word counts. Octave's own `randn` is a different algorithm, so `replay.m` loads the Mersenne Twister state of seed 42 (`mt19937_seed42_state.txt`) into `zig_randn_from_state.m`. Positions in `compare.csv` are 0-based. The first draws (-0.5382, 0.8672, 0.9760) match a MATLAB export of `rng(42); randn`.

## Status

- Found with `rngdetect` version 0.1.0 (Europe PMC table screen, 2026-11-20).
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

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13385775.1/PMC13385775.1.pdf [page 14], x 'p14-fam3' | `matlab:normal`, seed 42, value = `297.9435626790666 + 30.955703565597545 * draw` | — | 0–19 | 0 of 18 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC13385775.1/PMC13385775.1.pdf [page 14], x 'p14-fam5' | `matlab:normal`, seed 42, value = `221.3682835155414 + 36.65837658883537 * draw` | — | 40–53 | 0 of 12 |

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
| `Scientific-Reports-2026-PMC13385775-10.1038--s41598-026-47012-9-fig7-scatter-points.csv` | the 38 plotted points of Fig. 7 in axis units |
| `axes.csv` | tick marks used for the axis calibration |
| `extract_figure_points.py` | reads the points and ticks from `sources/` (PDF, not committed) |
| `replay.py` | NumPy regeneration and comparison; writes `compare.csv` |
| `replay.m`, `zig_randn_from_state.m`, `mt19937_seed42_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated and difference for every point |
| `checks.py` | supporting observations 1-5 and the checks under "Not explained" |
| `make_overlays.py`, `overlays/` | overlay figures |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python extract_figure_points.py   # needs sources/10.1038--s41598-026-47012-9.pdf
python replay.py
python checks.py
octave --no-gui --quiet replay.m
python make_overlays.py
cd rngdetect_replay_kit && python replay.py
```

**Funding stated** (Funding; Acknowledgements). "This work was supported by the “2024 On-Campus Mentorship Research Project of Guangzhou Huashang College: An Empirical Study on the Positive Effects of Physical Exercise Intervention on College Students’ Mental Health” (Grant No. 2024HSDS17); and the Regular Project of the 14th Five-Year Plan for the Development of Philosophy and Social Sciences in Guangzhou in 2025—“Research on Sports Events Empowering the Spread of Lingnan Culture and the Construction of Local Identity in the Context of Guangzhou’s High-quality Development” (Project Number: 2025GZGJ254)." "This research was funded by the 2023 Guangdong Provincial Quality Engineering Project (Grant No. XXXXXXXX) and the 2023-2025 Guangdong Provincial Education Science Planning Project (Higher Education Special Project) (Grant No. 2023GXJK343)."
