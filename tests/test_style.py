from __future__ import annotations

import inspect

import matplotlib as mpl
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import pytest

import rosen_style

GOLDEN_RATIO = (1 + 5**0.5) / 2


def test_style_has_readable_type_and_minor_ticks():
    style = rosen_style.settings()
    assert style["font.size"] >= 10
    assert style["axes.grid"] is False
    assert style["xtick.minor.visible"] is True
    assert style["ytick.minor.visible"] is True
    assert style["image.cmap"] == "plasma"


def test_canvas_widths_and_aspect_ratio():
    single = rosen_style.settings()
    double = rosen_style.settings(wide=True)
    assert single["figure.figsize"][0] == 3.25
    assert double["figure.figsize"][0] == 7.0
    assert single["figure.figsize"][1] == pytest.approx(3.25 / GOLDEN_RATIO)
    assert double["figure.figsize"][1] == pytest.approx(7.0 / GOLDEN_RATIO)
    assert rosen_style.settings(square=True)["figure.figsize"] == [3.25, 3.25]
    assert rosen_style.settings(wide=True, square=True)["figure.figsize"] == [7.0, 7.0]


def test_there_is_one_style_with_keyword_only_options():
    for function in (rosen_style.settings, rosen_style.use, rosen_style.context):
        parameters = inspect.signature(function).parameters
        assert list(parameters) == ["wide", "square"]
        assert all(p.kind is p.KEYWORD_ONLY for p in parameters.values())


def test_context_restores_matplotlib_settings():
    original = mpl.rcParams["axes.spines.top"]
    with rosen_style.context():
        assert mpl.rcParams["axes.spines.top"] is False
    assert mpl.rcParams["axes.spines.top"] == original


def test_use_applies_style_globally():
    with mpl.rc_context():
        rosen_style.use(wide=True)
        assert mpl.rcParams["figure.figsize"] == [
            7.0,
            pytest.approx(7.0 / GOLDEN_RATIO),
        ]
        assert mpl.rcParams["axes.spines.right"] is False


def test_style_renders(tmp_path):
    with rosen_style.context():
        figure, axes = plt.subplots()
        axes.plot([0, 1, 2], [0, 1, 0], label="signal")
        axes.set(xlabel="Time (s)", ylabel="Value (a.u.)")
        axes.legend()
        figure.savefig(tmp_path / "figure.png")
        plt.close(figure)
    assert (tmp_path / "figure.png").stat().st_size > 0


@pytest.mark.parametrize(
    ("kwargs", "inches"),
    [
        ({}, (3.25, 3.25 / GOLDEN_RATIO)),
        ({"wide": True}, (7.0, 7.0 / GOLDEN_RATIO)),
        ({"square": True}, (3.25, 3.25)),
    ],
)
def test_saved_png_keeps_exact_canvas_size(tmp_path, kwargs, inches):
    with rosen_style.context(**kwargs):
        figure, axes = plt.subplots()
        axes.plot([0, 1, 2], [0, 1, 0])
        axes.set(xlabel="Time (s)", ylabel="Value (a.u.)")
        figure.savefig(tmp_path / "figure.png")
        plt.close(figure)
    # Matplotlib truncates fractional pixels when rasterizing.
    height, width = mpimg.imread(tmp_path / "figure.png").shape[:2]
    assert width == int(inches[0] * 600)
    assert height == int(inches[1] * 600)


def test_display_dpi_is_separate_from_saved_dpi():
    style = rosen_style.settings()
    assert style["savefig.dpi"] == 600
    assert style["figure.dpi"] < style["savefig.dpi"]
