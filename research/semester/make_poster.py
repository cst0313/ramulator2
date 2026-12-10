"""Build the portrait poster and a Plotly companion from the same paired data."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.lines import Line2D
from matplotlib.ticker import PercentFormatter
import numpy as np
import pandas as pd
import plotly.graph_objects as go

from plot_results import STANDARDS, read_samples


INK = "#202724"
BODY = "#39423e"
SOFT = "#58665e"
GREEN = "#17604f"
RUST = "#a44d31"
RULE = "#c8d0ca"
FORK = "https://github.com/cst0313/ramulator2/tree/research/semester-report-2026-12-09/research/semester"
FILES = FORK.replace("/tree/", "/blob/")
COMPARISONS = {
    "Original scheduler": (GREEN, -.15),
    "Faster single shortcut": (RUST, .15),
}
CASES = [
    (standard, traffic, q, f"{standard}  ·  {description}")
    for standard in STANDARDS[1:]
    for traffic, q, description in (("read", 128, "reads, queue 128"), ("mixed", 512, "mixed, queue 512"))
]


def paired_results():
    samples, _, _ = read_samples(6661, STANDARDS[1:])
    wide = samples.pivot(index=["standard", "traffic", "q", "tag"], columns="mode",
                         values="process_seconds")
    rows = []
    for row, (standard, traffic, q, case) in enumerate(CASES):
        rounds = wide.loc[(standard, traffic, q)]
        for comparison, (_, offset) in COMPARISONS.items():
            arm = pd.Series("baseline", index=rounds.index)
            if comparison == "Faster single shortcut":
                arm = rounds[["forward", "dominance"]].idxmin(axis=1)
            before = rounds.to_numpy()[np.arange(len(rounds)), rounds.columns.get_indexer(arm)]
            paired = pd.DataFrame({
                "case": case, "row": row, "comparison": comparison,
                "round": rounds.index.str.removeprefix("r").astype(int) + 1, "arm": arm.to_numpy(),
                "before": before, "combined": rounds["combined"].to_numpy(),
                "y": row + offset + np.linspace(-.082, .082, len(rounds)),
            })
            paired["saved"] = 100 * (paired["before"] - paired["combined"]) / paired["before"]
            rows.append(paired)
    return pd.concat(rows, ignore_index=True)


def label(fig, x, y, words, size, *, color=INK, bold=False, family="DejaVu Sans", url=None):
    return fig.text(x, y, words, fontsize=size, weight="bold" if bold else "normal",
                    fontfamily=family, color=color, va="top", linespacing=1.30, url=url)


def para(fig, x, y, width, prose, size=22, *, color=BODY):
    renderer = fig.canvas.get_renderer()
    font = FontProperties(family="DejaVu Sans", size=size)
    lines = []
    line = ""
    for word in prose.split():
        candidate = " ".join(filter(None, (line, word)))
        length, _, _ = renderer.get_text_width_height_descent(candidate, font, ismath=False)
        if length > width * fig.bbox.width and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    lines.append(line)
    return label(fig, x, y, "\n".join(lines), size, color=color)


def rule(fig, x1, x2, y, color=RULE, width=.9):
    fig.add_artist(Line2D((x1, x2), (y, y), transform=fig.transFigure, color=color, lw=width))


def timing_chart(fig, records):
    ax = fig.add_axes((.267, .344, .638, .169))
    for row, (_, _, _, case) in enumerate(CASES):
        for comparison, (color, offset) in COMPARISONS.items():
            group = records.loc[(records["case"] == case) & (records["comparison"] == comparison)]
            values = group["saved"]
            center = row + offset
            median = values.median()
            ax.hlines(center, values.min(), values.max(), color=color, alpha=.73, lw=2, zorder=2)
            ax.scatter(values, group["y"], facecolor="white", edgecolor=color, s=52,
                       linewidth=1.25, zorder=3)
            ax.plot([median, median], [center - .10, center + .10], color=color, lw=2.9, zorder=4)
            ax.text(values.max() + .55, center, f"{median:.1f}%", color=color, va="center",
                    fontsize=16, fontweight="bold")
    for y in (.5, 1.5, 2.5, 3.5, 4.5):
        ax.axhline(y, color=RULE, linewidth=.55, alpha=.64, zorder=1)
    ax.set(yticks=range(len(CASES)), yticklabels=[case for *_, case in CASES],
           xlim=(0, 27), ylim=(5.57, -.55), xticks=[0, 5, 10, 15, 20, 25])
    ax.set_xlabel("Whole-process time saved by the combined scheduler", fontsize=20, color=INK,
                  labelpad=10)
    ax.xaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.tick_params(axis="both", labelsize=18, colors=BODY, length=0, pad=9)
    ax.grid(axis="x", color=RULE, linewidth=.8)
    ax.axvline(0, color=SOFT, linewidth=1.3, linestyle=":")
    ax.spines[:].set_visible(False)


def interactive_chart(records, output):
    fig = go.Figure()
    for comparison, (color, offset) in COMPARISONS.items():
        group = records.loc[records["comparison"] == comparison]
        ranges_x, ranges_y = [], []
        for row, case_values in group.groupby("row"):
            center = row + offset
            ranges_x.extend([case_values["saved"].min(), case_values["saved"].max(), None])
            ranges_y.extend([center, center, None])
        medians = group.groupby("row")["saved"].median()
        fig.add_scatter(x=ranges_x, y=ranges_y, mode="lines", line=dict(color=color, width=2),
                        showlegend=False, hoverinfo="skip", legendgroup=comparison)
        fig.add_scatter(
            x=group["saved"].tolist(), y=group["y"].tolist(), mode="markers", name=comparison,
            marker=dict(color=color, size=8, symbol="circle-open"), legendgroup=comparison,
            customdata=group[["case", "round", "arm", "before", "combined"]].values.tolist(),
            hovertemplate=(
                "%{customdata[0]} · round %{customdata[1]}<br>"
                "Comparator: %{customdata[2]} (%{customdata[3]:.4f} s)<br>"
                "Combined: %{customdata[4]:.4f} s<br>"
                "%{x:.2f}% less whole-process time<extra></extra>"
            ),
        )
        fig.add_scatter(x=medians.tolist(), y=(medians.index + offset).tolist(), mode="markers",
                        marker=dict(color=color, size=13, symbol="line-ns", line=dict(width=2, color=color)),
                        name=f"{comparison} median", showlegend=False, legendgroup=comparison,
                        hovertemplate="Median %{x:.2f}%<extra></extra>")
    fig.update_layout(
        title=dict(text="How much time did the combined scheduler save?",
                   subtitle=dict(text="Job 6661 · dots are paired rounds · lines are observed ranges")),
        template="plotly_white", height=530, font=dict(size=15, color=INK),
        legend=dict(orientation="h", y=1.0, x=0), margin=dict(l=200, r=35, t=110, b=70),
        xaxis=dict(title="Whole-process time saved by the combined scheduler", range=[0, 27],
                   ticksuffix="%", dtick=5, zeroline=True),
        yaxis=dict(tickmode="array", tickvals=list(range(len(CASES))),
                   ticktext=[case for *_, case in CASES], range=[5.55, -.55], showgrid=False),
    )
    fig.write_html(output, include_plotlyjs="cdn", div_id="ramulator-poster-pairs")


def make_poster(output, preview, interactive):
    records = paired_results()
    medians = records.groupby(["comparison", "case"])["saved"].median()
    original = medians["Original scheduler"]
    fastest = medians["Faster single shortcut"]
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(24, 36), dpi=100, facecolor="white")

    label(fig, .056, .958, "When can Ramulator skip\na DRAM timing check?", 62,
          family="DejaVu Serif", bold=True)
    para(fig, .056, .883, .86,
         "A busy memory simulator keeps checking requests that are still waiting. "
         "We measured how much time a cheaper scheduler saved, and studied when it is safe to skip a check.", 27)
    label(fig, .056, .827, "Jeffrey Chang  ·  Semester research  ·  December 2026", 20, color=SOFT)
    rule(fig, .056, .94, .801, GREEN, 2)

    label(fig, .056, .780, "Why the queue gets scanned again", 29, bold=True)
    para(fig, .056, .756, .414,
         "One read may require three steps. If a different row is open, close it, open the row you need, "
         "then issue the read.", 22)
    for x, word in ((.056, "Close old row"), (.206, "Open new row"), (.370, "Read")):
        label(fig, x, .710, word, 21, color=GREEN, bold=True)
    for x in (.171, .331):
        label(fig, x, .710, "→", 22, color=SOFT)
    para(fig, .056, .683, .414,
         "While the request waits, other commands change what can issue. The scheduler checks which command each "
         "request needs next and whether that command can issue now.", 22)

    label(fig, .535, .780, "When a timing answer cannot matter", 29, bold=True)
    para(fig, .535, .756, .405,
         "The scheduler picks a ready request first. If both are ready, the earlier arrival wins.", 22)
    for x, heading in ((.535, "Request"), (.699, "Arrived"), (.827, "Ready now?")):
        label(fig, x, .716, heading, 18, color=SOFT)
    rule(fig, .535, .94, .704)
    for y, request, arrival, ready, color in (
        (.699, "First choice", "Cycle 8", "Yes", GREEN),
        (.683, "Challenger", "Cycle 11", "Either answer", BODY),
    ):
        label(fig, .535, y, request, 19, color=color, bold=True)
        label(fig, .699, y, arrival, 19, color=color)
        label(fig, .827, y, ready, 19, color=color)
    para(fig, .535, .654, .405,
         "The later request loses if it is blocked. It also loses if it is ready. Its readiness cannot change this choice.", 22)

    rule(fig, .056, .94, .617)
    label(fig, .056, .600, "How much whole-process time did we save?", 32, bold=True)
    para(fig, .056, .574, .883,
         f"The combined RowHit scheduler used {original.min():.0f}–{original.max():.0f}% less time than the original and "
         f"{fastest.min():.0f}–{fastest.max():.0f}% less than the faster single shortcut in each round. "
         "It combines direct handler calls, reuse of a bank lookup, and the timing shortcut above.", 23)
    label(fig, .067, .533, "○  Compared with the original scheduler", 19, color=GREEN, bold=True)
    label(fig, .547, .533, "○  Compared with the faster single shortcut", 19, color=RUST, bold=True)
    timing_chart(fig, records)
    para(fig, .056, .309, .883,
         "Each dot compares two runs from the same round. The line spans the five observations and the tick marks their median. "
         "Percentage saved uses the comparison run as the denominator.",
         18, color=SOFT)
    para(fig, .056, .282, .883,
         "Job 6661 used one Arm allocation. DDR5 ran with GenericDDR. HBM3 and HBM4 ran with HBM34. "
         "The chart shows within-allocation variation. It cannot estimate differences across machines.", 18, color=SOFT)

    rule(fig, .056, .94, .248)
    label(fig, .056, .230, "When skipping changes the run", 29, bold=True)
    para(fig, .056, .205, .414,
         "Suppose a timing check returns false before a later step can log an event. Dropping the check may "
         "create a log entry that never happened. Throwing or failing to return can matter too.", 22)
    label(fig, .056, .157, "false → stop → no event", 23, color=RUST, bold=True)
    para(fig, .056, .130, .414,
         "In the model, keep the checks through the last possible effect. Work after that point can be removed "
         "if it always returns safely and has no observable effects. We checked 37,448 model cases.", 20)

    label(fig, .535, .230, "What we still need to show", 29, bold=True)
    para(fig, .535, .205, .405,
         "Job 6663 showed that the public timing call can resolve to a different implementation. "
         "We still lack evidence that the actual call always reaches the analyzed code and traverses a valid, finite tree.", 22)
    para(fig, .535, .155, .405,
         "Next, test whether an explicit interface can keep an independent effect and remove a real traversal, "
         "while extensions that depend on the result continue to work. Check behavior before measuring speed.", 20)

    rule(fig, .056, .94, .081, GREEN, 1.4)
    label(fig, .056, .067, "Full report and source map", 17, color=GREEN, bold=True, url=f"{FILES}/article.md")
    label(fig, .365, .067, "Interactive chart (HTML)", 17, color=GREEN, bold=True, url=f"{FILES}/figures/poster-pairs.html")
    label(fig, .675, .067, "Evidence and verification", 17, color=GREEN, bold=True, url=f"{FILES}/verification.md")
    para(fig, .056, .046, .883,
         "Prior work  ·  Rixner et al., Memory Access Scheduling (ISCA 2000)  ·  "
         "Bodík and Gupta, Partial Dead Code Elimination Using Slicing Transformations (PLDI 1997).",
         15, color=SOFT)

    if preview:
        fig.savefig(preview, dpi=65)
    fig.savefig(output, metadata={"Title": "When can Ramulator skip a DRAM timing check?",
                                 "Author": "Jeffrey Chang", "CreationDate": None})
    plt.close(fig)
    if interactive:
        interactive_chart(records, interactive)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path)
    parser.add_argument("--interactive", type=Path)
    args = parser.parse_args()
    make_poster(args.output, args.preview, args.interactive)
