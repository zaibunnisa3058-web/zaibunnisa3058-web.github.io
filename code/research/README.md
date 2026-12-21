# Calculations behind the research reports

Read the [research reports](https://zaibunnisa3058-web.github.io/#projects) for methods and sources. Each calculation isolates one part of the question. The examples do not expose industrial or university solver files.

## Reproduction

Use Python 3 with NumPy, Pillow, Matplotlib, DejaVu Sans regular and bold, and FFmpeg with libx264. Run the following command from the root of a working copy. The temporary output folders keep the published assets unchanged.

```sh
python -B code/research/render.py --output examples_out --media previews cells fsi reactor nanofluid
```

Use the optional argument `--fonts` for the folder containing DejaVuSans.ttf and DejaVuSans-Bold.ttf if the default Linux font directory does not apply.

The second command needs the public velocity samples. Follow the [cylinder solver instructions](../wake/README.md) through generation of the 36 binary files in `code/wake/results/cycle`. Return to the root and run the following command.

```sh
python -B code/research/render.py --cycle code/wake/results/cycle --output examples_out --media previews decomposition
```

The renderer writes each numerical table to the output folder and the annotated sequence and poster to the media folder. All five use 12 display frames per second. Three vary an input parameter. The battery sequence compares two configurations. Only the decomposition maps follow successive simulated times.

## Sources and checks

* [Water treatment](https://zaibunnisa3058-web.github.io/projects/reactor/) uses ideal passages of equal volume. The fraction in passage A varies from 0.50 to 0.90. The mean time, weighted by flow, must remain V/Q. The standard deviation is normalized by V/Q. The hypothetical splits are independent of any industrial data.
* [Flexible plate](https://zaibunnisa3058-web.github.io/projects/fsi/) uses the power law discussed by [Verma et al.](https://doi.org/10.1063/5.0356185) for n = 0.4, 1 and 1.2. Ratios start at one. Plate stress would require the coupled solution.
* [Nanofluid](https://zaibunnisa3058-web.github.io/projects/nanofluid/) applies Eq. 5 and the material values in [Un Nisa et al.](https://doi.org/10.1016/j.cjph.2019.02.029) over assumed volume fractions. Both series return the conductivity of water at zero particles. The CSV records W/(m·K). Multiply its last column by 1,000 for the plotted difference.
* [Battery module](https://zaibunnisa3058-web.github.io/projects/cells/) uses the approximate ranges reported for Line 7 in the discussion of Figure 10 of the manuscript by Un Nisa, Lavrentev and Tarokh. The percentage comes from two rounded ranges. No pointwise temperatures or physical dimensions were inferred.
* [Decomposition](https://zaibunnisa3058-web.github.io/projects/decomposition/) uses the separate public Re = 100 cylinder case. Each field is a 123 by 303 grid with u and v in m/s. After excluding the body and subtracting the temporal mean at each location, the script uses a singular value decomposition. It checks the full cycle residual against the discarded squared singular values. Frame numbers in the CSV start at 1. Errors are fractions. The plotted residual is v from the simulation minus v from the reconstruction. The error norms include both velocity components. These are the same samples used to estimate the modes.
