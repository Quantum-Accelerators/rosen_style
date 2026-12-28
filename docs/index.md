# rosen_style

Readable Matplotlib defaults for Rosen Research Group papers and presentations.

```python
import matplotlib.pyplot as plt
import rosen_style

with rosen_style.context():
    fig, ax = plt.subplots()
    ax.plot([0, 1, 2], [0, 1, 0], marker="o")
    ax.set(xlabel="Time (s)", ylabel="Response (a.u.)")
    fig.savefig("response.pdf")
```

Install with `pip install git+https://github.com/Quantum-Accelerators/rosen_style.git`.
Use `wide=True` for a 7-inch-wide figure or `square=True` for parity plots and
heatmaps. The same style serves slides: scale the figure on the slide.
The context manager restores your previous Matplotlib settings on exit.

