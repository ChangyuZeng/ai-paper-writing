#!/usr/bin/env python3
"""Minimal plotting helpers for AI/ML paper figures.

Designed to pair with ``academic_plot.mplstyle``. Matplotlib is imported lazily
so dimension helpers and color constants can be inspected even in environments
without matplotlib installed.
"""

from __future__ import annotations

from pathlib import Path
from typing import Dict, Mapping, Optional, Sequence, Tuple

STYLE_PATH = Path(__file__).with_name("academic_plot.mplstyle")

# Okabe-Ito colorblind-safe palette
OKABE_ITO: Dict[str, str] = {
    "blue": "#0072B2",
    "vermilion": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "orange": "#E69F00",
    "sky": "#56B4E9",
    "yellow": "#F0E442",
    "black": "#000000",
}

# Approximate text/column widths in inches for major ML/CV venues.
# Always verify against the current year's official LaTeX style file.
VENUE_WIDTHS_IN: Dict[str, Dict[int, float]] = {
    "neurips": {1: 5.50, 2: 5.50},  # NeurIPS uses a single 5.5 in text column
    "icml": {1: 3.25, 2: 6.75},
    "cvpr": {1: 3.27, 2: 6.875},
    "iccv": {1: 3.27, 2: 6.875},
    "acl": {1: 3.03, 2: 6.30},
    "ieee": {1: 3.50, 2: 7.16},
}


def _require_matplotlib():
    try:
        import matplotlib.pyplot as plt
    except ImportError as exc:
        raise ImportError(
            "matplotlib is required for plotting functions. "
            "Install it with `pip install matplotlib` in your Python environment."
        ) from exc
    return plt


def use_academic_style(style_path: Optional[Path] = None) -> None:
    """Apply the bundled ``academic_plot.mplstyle`` stylesheet."""
    plt = _require_matplotlib()
    path = Path(style_path) if style_path is not None else STYLE_PATH
    plt.style.use(str(path))


def set_figsize(
    venue: str = "icml",
    columns: int = 1,
    height_ratio: float = 0.68,
    fraction: float = 1.0,
) -> Tuple[float, float]:
    """Compute (width, height) in inches for a target conference layout.

    Args:
        venue: One of ``neurips``, ``icml``, ``cvpr``, ``iccv``, ``acl``, ``ieee``.
        columns: ``1`` for single-column width, ``2`` for full two-column span.
        height_ratio: ``height / width`` ratio (default ``0.68``).
        fraction: Scaling factor of the column/page width (default ``1.0``).
    """
    key = venue.lower()
    if key not in VENUE_WIDTHS_IN:
        supported = ", ".join(sorted(VENUE_WIDTHS_IN))
        raise ValueError(f"Unknown venue {venue!r}. Supported: {supported}")
    if columns not in (1, 2):
        raise ValueError("columns must be 1 or 2")
    if height_ratio <= 0 or fraction <= 0:
        raise ValueError("height_ratio and fraction must be positive")

    width = VENUE_WIDTHS_IN[key][columns] * fraction
    height = width * height_ratio
    return (round(width, 3), round(height, 3))


def style_axes(
    ax,
    *,
    xlabel: Optional[str] = None,
    ylabel: Optional[str] = None,
    title: Optional[str] = None,
    grid_axis: Optional[str] = "y",
    zero_ylim: bool = False,
) -> None:
    """Apply clean axis formatting: hide top/right spines and keep a subtle grid."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_axisbelow(True)

    if grid_axis is None:
        ax.grid(False)
    else:
        ax.grid(False)
        ax.grid(True, axis=grid_axis, color="#D9D9D9", linewidth=0.6, alpha=0.7)

    if xlabel is not None:
        ax.set_xlabel(xlabel)
    if ylabel is not None:
        ax.set_ylabel(ylabel)
    if title is not None:
        ax.set_title(title)
    if zero_ylim:
        _, top = ax.get_ylim()
        ax.set_ylim(0, top * 1.22 if top > 0 else 1.0)


def annotate_error_note(
    ax,
    *,
    error_type: str = "SD",
    n: Optional[int] = None,
    loc: str = "upper right",
) -> None:
    """Place a concise error-bar definition and sample-size note on an axis."""
    note = f"Error bars: {error_type}"
    if n is not None:
        note += f" (n={n})"

    coords = {
        "upper right": (0.98, 0.97, "right", "top"),
        "upper left": (0.02, 0.97, "left", "top"),
        "lower right": (0.98, 0.04, "right", "bottom"),
        "lower left": (0.02, 0.04, "left", "bottom"),
    }
    if loc not in coords:
        raise ValueError(f"loc must be one of {sorted(coords)}")
    x, y, ha, va = coords[loc]
    ax.text(
        x,
        y,
        note,
        transform=ax.transAxes,
        ha=ha,
        va=va,
        fontsize=6.8,
        color="#555555",
    )


def plot_grouped_bars(
    ax,
    categories: Sequence[str],
    series: Mapping[str, Sequence[float]],
    *,
    errors: Optional[Mapping[str, Sequence[float]]] = None,
    error_type: str = "SD",
    n: Optional[int] = None,
    ylabel: str = "",
    value_fmt: Optional[str] = "{:.1f}",
    colors: Optional[Sequence[str]] = None,
) -> None:
    """Draw a zero-baseline grouped bar chart with optional error bars and value labels."""
    _require_matplotlib()
    names = list(series.keys())
    n_groups = len(categories)
    n_series = len(names)
    if n_groups == 0 or n_series == 0:
        raise ValueError("categories and series must be non-empty")

    palette = list(colors) if colors is not None else list(OKABE_ITO.values())
    total_width = 0.78
    bar_width = total_width / n_series
    centers = list(range(n_groups))

    for s_idx, name in enumerate(names):
        vals = list(series[name])
        if len(vals) != n_groups:
            raise ValueError(f"Series {name!r} length {len(vals)} != {n_groups}")
        errs = list(errors[name]) if (errors and name in errors) else None
        offset = (s_idx - (n_series - 1) / 2.0) * bar_width
        xs = [c + offset for c in centers]
        bars = ax.bar(
            xs,
            vals,
            width=bar_width * 0.92,
            label=name,
            color=palette[s_idx % len(palette)],
            edgecolor="none",
            yerr=errs,
            error_kw={"elinewidth": 0.9, "capsize": 2.2, "ecolor": "#333333"},
        )
        if value_fmt is not None:
            for b_idx, bar in enumerate(bars):
                val = vals[b_idx]
                err_pad = errs[b_idx] if errs is not None else 0.0
                ax.annotate(
                    value_fmt.format(val),
                    xy=(bar.get_x() + bar.get_width() / 2.0, val + err_pad),
                    xytext=(0, 2.5),
                    textcoords="offset points",
                    ha="center",
                    va="bottom",
                    fontsize=6.8,
                    color="#222222",
                )

    ax.set_xticks(centers)
    ax.set_xticklabels(categories)
    style_axes(ax, ylabel=ylabel, grid_axis="y", zero_ylim=True)
    ax.legend(ncol=min(n_series, 3), loc="upper left", columnspacing=1.0, handletextpad=0.5)
    if errors:
        annotate_error_note(ax, error_type=error_type, n=n, loc="upper right")


def plot_dumbbell(
    ax,
    categories: Sequence[str],
    baseline: Sequence[float],
    proposed: Sequence[float],
    *,
    baseline_label: str = "Baseline",
    proposed_label: str = "Proposed",
    xlabel: str = "",
    value_fmt: str = "{:.0f}",
) -> None:
    """Draw a clean horizontal dumbbell plot comparing two paired conditions.

    Uses hollow circles for baseline and filled squares for proposed so the
    comparison remains readable in grayscale printouts.
    """
    _require_matplotlib()
    if not (len(categories) == len(baseline) == len(proposed)):
        raise ValueError("categories, baseline, and proposed must have equal length")

    ys = list(range(len(categories)))
    for y, b_val, p_val in zip(ys, baseline, proposed):
        ax.plot([b_val, p_val], [y, y], color="#999999", linewidth=1.2, zorder=1)

    ax.scatter(
        baseline,
        ys,
        marker="o",
        s=36,
        facecolors="white",
        edgecolors=OKABE_ITO["blue"],
        linewidths=1.3,
        label=baseline_label,
        zorder=3,
    )
    ax.scatter(
        proposed,
        ys,
        marker="s",
        s=36,
        facecolors=OKABE_ITO["vermilion"],
        edgecolors=OKABE_ITO["vermilion"],
        linewidths=1.0,
        label=proposed_label,
        zorder=3,
    )

    span = max(max(baseline), max(proposed)) - min(min(baseline), min(proposed))
    pad = span * 0.04 if span > 0 else 1.0
    for y, b_val, p_val in zip(ys, baseline, proposed):
        b_ha = "right" if b_val <= p_val else "left"
        p_ha = "left" if p_val >= b_val else "right"
        b_dx = -pad if b_val <= p_val else pad
        p_dx = pad if p_val >= b_val else -pad
        ax.text(b_val + b_dx, y, value_fmt.format(b_val), va="center", ha=b_ha, fontsize=7.2)
        ax.text(p_val + p_dx, y, value_fmt.format(p_val), va="center", ha=p_ha, fontsize=7.2)

    ax.set_yticks(ys)
    ax.set_yticklabels(categories)
    ax.invert_yaxis()
    ax.set_ylim(len(categories) - 0.45, -0.55)
    xmin, xmax = ax.get_xlim()
    ax.set_xlim(xmin - pad * 2.5, xmax + pad * 2.5)
    style_axes(ax, xlabel=xlabel, grid_axis="x", zero_ylim=False)
    ax.legend(loc="best")


def save_figure(
    fig,
    stem: str | Path,
    *,
    formats: Sequence[str] = ("pdf", "png"),
    dpi: int = 300,
) -> list[Path]:
    """Save figure to vector PDF (recommended for papers) and optional PNG preview."""
    stem_path = Path(stem)
    stem_path.parent.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for fmt in formats:
        out = stem_path.with_suffix(f".{fmt.lstrip('.')}")
        fig.savefig(out, dpi=dpi)
        written.append(out)
    return written


def _run_demo(out_dir: Path) -> list[Path]:
    plt = _require_matplotlib()
    use_academic_style()

    fig, (ax1, ax2) = plt.subplots(
        1,
        2,
        figsize=set_figsize(venue="icml", columns=2, height_ratio=0.38),
    )

    plot_grouped_bars(
        ax1,
        categories=["Split A", "Split B", "Split C"],
        series={"Baseline": [74.2, 68.5, 81.0], "Selective": [76.8, 71.1, 82.4]},
        errors={"Baseline": [0.4, 0.6, 0.3], "Selective": [0.3, 0.5, 0.4]},
        error_type="SD",
        n=5,
        ylabel="Top-1 Accuracy (%)",
    )
    ax1.set_title("(a) Equal-budget accuracy (synthetic)")

    plot_dumbbell(
        ax2,
        categories=["Median", "P95"],
        baseline=[40, 90],
        proposed=[32, 96],
        baseline_label="No cache",
        proposed_label="Cached",
        xlabel="Latency (ms)",
    )
    ax2.set_title("(b) Latency tradeoff (synthetic)")

    fig.tight_layout()
    paths = save_figure(fig, out_dir / "demo_academic_plot", formats=("pdf", "png"))
    plt.close(fig)
    return paths


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Generate a synthetic demo figure.")
    parser.add_argument(
        "--demo-out",
        type=Path,
        default=Path("/tmp/ai-paper-writing-plot-demo"),
        help="Output directory for demo PDF and PNG files.",
    )
    cli_args = parser.parse_args()
    outputs = _run_demo(cli_args.demo_out)
    for p in outputs:
        print(f"Wrote {p}")
