# rosen_style

Consistent, readable Matplotlib defaults for Rosen Research Group papers and presentations.

## Install

```bash
pip install git+https://github.com/Quantum-Accelerators/rosen_style.git
```

## Use

```python
import matplotlib.pyplot as plt
import rosen_style

rosen_style.use("paper")  # or "presentation"
fig, ax = plt.subplots()
ax.plot([0, 1, 2], [0, 1, 0])
ax.set(xlabel="Time (s)", ylabel="Response (a.u.)")
```

Use a context manager to apply a style temporarily:

```python
import matplotlib.pyplot as plt
import rosen_style

with rosen_style.context("paper"):
    fig, ax = plt.subplots()
    ax.scatter([1, 2, 3], [2.1, 3.8, 6.2])
    ax.set(xlabel="Concentration (mol/L)", ylabel="Response (a.u.)")
    fig.savefig("response.png")  # saved at the style default of 600 DPI
```

Paper figures default to a 3.25-inch width, with height chosen using the golden ratio. Use `wide=True` for a 7-inch-wide figure:

```python
with rosen_style.context("paper", wide=True):
    fig, ax = plt.subplots()
    ax.plot([0, 1, 2], [0, 1, 0])
    fig.savefig("wide.png")
```

Pass `square=True` for equal figure width and height, which is useful for parity plots and heatmaps. See the [main Matplotlib settings](src/rosen_style/_style.py) for the complete defaults.

Outside the `with` block, Matplotlib's previous settings are restored.

The defaults save at 600 DPI (figures display at 150 DPI on screen, so notebooks stay light), use a color-vision-friendly categorical cycle, the perceptually uniform `plasma` image colormap, readable labels, white saved backgrounds, no grid lines, and minor ticks in paper mode. Figure titles are intentionally left to captions or surrounding presentation content. Pair color with markers, line styles, or direct labels when it carries meaning.

## Examples

Line plot:

![Paper line plot](examples/paper.png)

Scatter plot (with `square=True`):

![Paper scatter plot](examples/paper_scatter.png)

Heatmap with a perceptually uniform color scale:

![Paper heatmap](examples/paper_heatmap.png)

### Multiple subpanels

The style works with Matplotlib's standard subplot layouts. Use `nrows` and
`ncols` to arrange panels; `wide=True` sets the total paper figure width to
7 inches. Font and line sizes stay
at paper defaults.

```python
with rosen_style.context("paper", wide=True):
    fig, axes = plt.subplots(2, 2, sharex=True, sharey=True)
    for ax in axes.flat:
        ax.plot([0, 1, 2], [0, 1, 0])
        ax.set(xlabel="Time (s)", ylabel="Response (a.u.)")
        ax.label_outer()
    fig.savefig("subpanels.pdf")
```

![Paper figure with four subpanels](examples/paper_subpanels.png)

## Common adjustments

**Long axis labels.** A single-column paper figure is about 2 inches tall, so a y-axis label of more than about 20 characters can be cut off ("Adsorption energy (eV)" is right at the limit). Shorten the label, or keep the width and raise the height:

```python
fig.set_figheight(2.6)
```

If a short y-axis label is still cut off on the left, Matplotlib picked wider tick labels after the layout was computed. Set the ticks explicitly, for example `ax.set_yticks(np.arange(-2, 3))`.

**Categorical axes.** Paper mode turns on minor ticks, which also appear between categories in bar charts and similar plots. Turn them off for that axis:

```python
from matplotlib.ticker import NullLocator

ax.bar(["Cu", "Pt", "Au"], [0.4, 0.9, 0.2])
ax.xaxis.set_minor_locator(NullLocator())
```

**Signed data.** The default `plasma` colormap suits ordered values. For data with a meaningful zero, such as differences, use a diverging colormap centered on zero:

```python
from matplotlib.colors import CenteredNorm

ax.imshow(delta, cmap="RdBu_r", norm=CenteredNorm())
```

## Design references

- [Claus O. Wilke, *Fundamentals of Data Visualization*](https://clauswilke.com/dataviz/)

There are also many excellent Python examples on [The Python Graph Gallery](https://www.python-graph-gallery.com/) and [Python Charts](https://python-charts.com/) websites. For what not to do, check out the "[Friends Don't Let Friends Make Bad Graphs](https://github.com/cxli233/FriendsDontLetFriends)" repository.
