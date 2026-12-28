from __future__ import annotations

import matplotlib as mpl
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
import pytest

import rosen_style


def test_paper_has_readable_type_and_minor_ticks():
    style = rosen_style.settings("paper")
    assert style["font.size"] >= 10
    assert style["axes.grid"] is False
    assert style["xtick.minor.visible"] is True
    assert style["ytick.minor.visible"] is True
    assert style["image.cmap"] == "plasma"


def test_presentation_is_larger_than_paper():
    paper = rosen_style.settings("paper")
    presentation = rosen_style.settings("presentation")
    assert presentation["font.size"] > paper["font.size"]
    assert presentation["axes.labelsize"] > paper["axes.labelsize"]
    assert presentation["figure.figsize"][0] > paper["figure.figsize"][0]
    assert rosen_style.settings("presentation", square=True)["figure.figsize"] == [
        12.0,
        12.0,
    ]


def test_paper_widths_and_aspect_ratio():
    single = rosen_style.settings("paper")
    double = rosen_style.settings("paper", wide=True)
    assert single["figure.figsize"][0] == 3.25
    assert double["figure.figsize"][0] == 7.0
    assert single["figure.figsize"][1] == pytest.approx(3.25 / ((1 + 5**0.5) / 2))
    assert double["figure.figsize"][1] == pytest.approx(7.0 / ((1 + 5**0.5) / 2))
    assert rosen_style.settings("paper", square=True)["figure.figsize"] == [3.25, 3.25]


def test_context_restores_matplotlib_settings():
    original_size = mpl.rcParams["font.size"]
    with rosen_style.context("presentation"):
        assert mpl.rcParams["font.size"] == 20
    assert mpl.rcParams["font.size"] == original_size


def test_styles_render(tmp_path):
    for name in ("paper", "presentation"):
        with rosen_style.context(name):
            figure, axes = plt.subplots()
            axes.plot([0, 1, 2], [0, 1, 0], label="signal")
            axes.set(xlabel="Time (s)", ylabel="Value (a.u.)")
            axes.legend()
            figure.savefig(tmp_path / f"{name}.png")
            plt.close(figure)
        assert (tmp_path / f"{name}.png").stat().st_size > 0


def test_switching_to_paper_resets_presentation_typography_and_spacing():
    keys = (
        "font.family",
        "mathtext.fontset",
        "axes.labelpad",
        "xtick.major.pad",
        "ytick.major.pad",
        "xtick.major.size",
        "ytick.major.size",
        "xtick.major.width",
        "ytick.major.width",
    )
    with mpl.rc_context():
        rosen_style.use("paper")
        expected = {key: mpl.rcParams[key] for key in keys}
        rosen_style.use("presentation")
        rosen_style.use("paper")
        assert {key: mpl.rcParams[key] for key in keys} == expected


def test_unknown_style_is_rejected():
    with pytest.raises(ValueError, match="Unknown style"):
        rosen_style.settings("cow")


@pytest.mark.parametrize(
    ("name", "kwargs", "inches"),
    [
        ("paper", {}, (3.25, 3.25 / ((1 + 5**0.5) / 2))),
        ("paper", {"wide": True}, (7.0, 7.0 / ((1 + 5**0.5) / 2))),
        ("paper", {"square": True}, (3.25, 3.25)),
        ("presentation", {}, (12.0, 6.75)),
    ],
)
def test_saved_png_keeps_exact_canvas_size(tmp_path, name, kwargs, inches):
    with rosen_style.context(name, **kwargs):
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
    for name in ("paper", "presentation"):
        style = rosen_style.settings(name)
        assert style["savefig.dpi"] == 600
        assert style["figure.dpi"] < style["savefig.dpi"]
