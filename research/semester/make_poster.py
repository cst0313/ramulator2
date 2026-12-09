"""Build the 24 x 36 inch portrait research poster from the semester evidence."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import Rectangle
import numpy as np

from plot_results import STANDARDS, read_samples


PAPER = "#f7f8f6"
WHITE = "#ffffff"
INK = "#172942"
BODY = "#33455b"
MUTED = "#546478"
TEAL = "#006c68"
RULE = "#c8d3d9"
WASH = "#e7f2ef"
BLUE_WASH = "#eaf0f6"
ORANGE = "#a34828"
ORANGE_WASH = "#fcf0e9"
FORK = "https://github.com/cst0313/ramulator2/tree/research/semester-report-2026-12-09/research/semester"
FILES = FORK.replace("/tree/", "/blob/")


def block(fig, x, y, width, height, color):
    fig.add_artist(Rectangle((x, y), width, height, transform=fig.transFigure,
                             facecolor=color, edgecolor="none", zorder=-1))


def text(fig, x, y, content, size, *, color=INK, bold=False, url=None):
    return fig.text(x, y, content, fontsize=size, weight="bold" if bold else "normal",
                    va="top", color=color, linespacing=1.28, url=url)


def paragraph(fig, x, y, width, content, size=23, *, color=BODY):
    renderer = fig.canvas.get_renderer()
    font = FontProperties(size=size)
    lines = []
    line = ""
    for word in content.split():
        candidate = " ".join(filter(None, (line, word)))
        length, _, _ = renderer.get_text_width_height_descent(candidate, font, ismath=False)
        if length > width * fig.bbox.width and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    lines.append(line)
    return text(fig, x, y, "\n".join(lines), size, color=color)


def section(fig, x, y, label):
    text(fig, x, y, label, 33, color=INK, bold=True)


def pipeline(fig):
    rows = (
        ("Frontend and admission", "Generate or retry. Map channel and address, then enqueue or forward."),
        ("Tick entry", "Advance clock and serve due reads. Refresh, then pre-schedule hooks."),
        ("Select a command", "Active, priority, then read/write. Resolve prerequisites and check timing."),
        ("Issue and observe", "Update timing, then bank state. Run on_issue before retiring the request."),
        ("Complete and account", "Promote or retire, run post-schedule hooks, drain and finalize."),
    )
    for index, (title, detail) in enumerate(rows):
        y = .599 - .027 * index
        block(fig, .049, y - .0216, .425, .0232, WHITE)
        block(fig, .049, y - .0216, .003, .0232, TEAL)
        text(fig, .061, y - .0025, title, 21, bold=True)
        text(fig, .061, y - .012, detail, 17.5, color=BODY)
    paragraph(fig, .049, .464, .425,
              "HBM34 can issue a column command before its row search. Pairing rules, callbacks and plugin effects can separate the two searches.", 19)


def dense_chart(fig, paired):
    ax = fig.add_axes((.640, .484, .295, .126))
    ax.set_facecolor(PAPER)
    work = (("read", 128), ("mixed", 512))
    labels = []
    for index, (standard, (traffic, q)) in enumerate(
        (standard, case) for standard in STANDARDS[1:] for case in work
    ):
        labels.append(f"{standard}  {traffic} q{q}")
        for comparator, offset, color in (("baseline", -.15, INK), ("best_single", .15, TEAL)):
            ratios = paired.loc[
                (paired["standard"] == standard) & (paired["traffic"] == traffic)
                & (paired["q"] == q) & (paired["metric"] == "process_seconds")
                & (paired["comparator"] == comparator), "ratio"
            ].to_numpy()
            y = index + offset
            ax.scatter(ratios, y + np.linspace(-.075, .075, len(ratios)), s=74, color=color,
                       alpha=.65, zorder=3)
            ax.scatter(np.median(ratios), y, marker="D", s=119, facecolor=WHITE,
                       edgecolor=color, linewidth=1.6, zorder=4)
    ax.set(
        yticks=range(len(labels)), yticklabels=labels, xlim=(1.00, 1.33), ylim=(5.57, -.52),
        xticks=[1., 1.05, 1.10, 1.15, 1.20, 1.25, 1.30],
        xlabel="Comparator / combined process time",
    )
    ax.tick_params(axis="both", labelsize=18, colors=BODY, length=0, pad=9)
    ax.xaxis.label.set_size(19)
    ax.xaxis.label.set_color(INK)
    ax.xaxis.set_major_formatter("{x:.2f}×")
    ax.grid(axis="x", color=RULE, linewidth=1)
    ax.axvline(1, color=MUTED, linewidth=1.3, linestyle=":")
    ax.spines[:].set_visible(False)
    text(fig, .535, .636, "●  Original", 19, color=INK, bold=True)
    text(fig, .653, .636, "●  Faster single in round", 19, color=TEAL, bold=True)
    text(fig, .846, .636, "◇  Median", 19, color=BODY)


def sliced_example(fig, x, y, first_effect):
    boxes = (
        ("Observe + test", WASH, TEAL) if first_effect else ("Test", BLUE_WASH, INK),
        ("Pure suffix", WHITE, MUTED) if first_effect else ("Observe + test", ORANGE_WASH, ORANGE),
    )
    for index, (label, fill, color) in enumerate(boxes):
        left = x + index * .136
        block(fig, left, y - .016, .116, .025, fill)
        text(fig, left + .007, y + .0021, label, 19, color=color, bold=True)
    text(fig, x + .118, y + .0021, "→", 22, color=MUTED)
    label = "1 removable" if first_effect else "0 removable"
    text(fig, x + .271, y + .0021, label, 19, color=TEAL if first_effect else ORANGE, bold=True)


def make_poster(output, preview):
    _, paired, _ = read_samples(6661, STANDARDS[1:])
    plt.rcParams.update({"font.family": "DejaVu Sans", "pdf.fonttype": 42})
    fig = plt.figure(figsize=(24, 36), dpi=100, facecolor=PAPER)

    block(fig, 0, .805, 1, .195, INK)
    block(fig, 0, .805, 1, .004, TEAL)
    text(fig, .049, .971, "RAMULATOR  /  SEMESTER RESEARCH", 22, color="#a6e2d8", bold=True)
    text(fig, .049, .947, "Exact acceleration inside\nbusy DRAM scheduling cycles", 64,
         color=WHITE, bold=True)
    paragraph(fig, .051, .878, .82,
              "Where can a cycle-accurate simulator do less work while preserving command times, "
              "request completion and extension behavior?", 28, color="#dce8f4")
    text(fig, .051, .823, "Jeffrey Chang  ·  9 December 2026  ·  Research in progress", 20, color=WHITE)

    for x, value, caption in (
        (.049, "1.215–1.304×", "Dense process speedup vs original"),
        (.367, "1.038–1.074×", "Dense process speedup vs faster single"),
        (.685, "37,448", "Finite model assignments checked"),
    ):
        block(fig, x, .729, .266, .055, WHITE)
        block(fig, x, .782, .266, .002, TEAL)
        text(fig, x + .011, .772, value, 35, color=TEAL, bold=True)
        text(fig, x + .011, .747, caption, 17.7, color=BODY)

    block(fig, .498, .193, .001, .508, RULE)
    section(fig, .049, .700, "Why work repeats")
    paragraph(fig, .049, .676, .425,
              "Queued requests persist across busy ticks. Each scan resolves live prerequisites and row hits. "
              "The controller checks the winner's timing again.", 23)
    paragraph(fig, .049, .637, .425,
              "The guarded region combines direct handler calls, bank-pointer forwarding and readiness dominance. "
              "It keeps publication order, stable arrival ties and extension hooks.", 21, color=TEAL)
    pipeline(fig)

    section(fig, .535, .700, "Paired evidence on Arm")
    paragraph(fig, .535, .676, .415,
              "DDR5 used GenericDDR. HBM3 and HBM4 used HBM34. Each used its own timing preset. "
              "Every dense case passed the predeclared paired gate against both comparators.", 23)
    dense_chart(fig, paired)
    paragraph(fig, .535, .454, .415,
              "Five rounds per case within one allocation. Dots are individual same-round ratios. "
              "The H264 memory-trace prefix and q32 cases are available in the article.", 19)

    block(fig, .049, .420, .902, .001, RULE)
    section(fig, .049, .405, "The limit of effect-preserving slicing")
    paragraph(fig, .049, .380, .425,
              "A ready incumbent makes a no-earlier challenger's readiness value irrelevant if comparison operands stay stable. "
              "A pure test can still determine whether a later effect occurs.", 23)
    paragraph(fig, .049, .333, .425,
              "In an ordered short-circuit query with independent gates, the worst-case prefix runs through the last possible effect. "
              "Only a certified pure, terminating suffix can be discarded.", 22, color=TEAL)
    sliced_example(fig, .049, .275, first_effect=True)
    sliced_example(fig, .049, .242, first_effect=False)
    paragraph(fig, .049, .211, .425,
              "Two-child model. The observed trace and exit status are preserved. "
              "The savings shown are maximum removable evaluations.", 18)

    section(fig, .535, .405, "Decision and next discriminator")
    text(fig, .535, .377, "Promote the scoped guarded combination", 23, color=TEAL, bold=True)
    paragraph(fig, .535, .363, .415,
              "The native result transfers across these configurations. Rebuilt exact representatives remain a separate comparator; "
              "maintained-index and guarded timing-update routes stay parked.", 20)
    text(fig, .535, .322, "Park transparent query slicing", 23, color=ORANGE, bold=True)
    paragraph(fig, .535, .308, .415,
              "Job 6663 found a looping-pure node body and locally bound recursion, with a preemptible public entry. "
              "Live-tree validity and progress remain unproved. Whole-call omission remains refused.", 20)
    text(fig, .535, .266, "Test one explicit effect boundary", 23, color=TEAL, bold=True)
    paragraph(fig, .535, .252, .415,
              "Require a supported positive case that keeps an independent effect and removes a certified traversal. "
              "Preserve the original path for result-dependent, throwing and opaque controls. Gate timing on semantics and coverage.", 20)

    block(fig, .049, .047, .902, .127, BLUE_WASH)
    text(fig, .064, .162, "Measurement and validity", 22, bold=True)
    paragraph(fig, .064, .149, .407,
              "Job 6661 · AArch64 · GCC 13.3 · one exclusive Slurm allocation · 300 timings. "
              "Simulation.run includes scheduling, refresh and drain. Process time also includes setup and output. "
              "Maintenance subcomponents were not timed separately.", 18)
    paragraph(fig, .064, .099, .407,
              "60 issued-command traces, 60 callback count/digest checks and 162 targeted comparisons. "
              "The finite slice model and prior Lean lemmas do not certify the C++ binaries.", 18)
    text(fig, .535, .162, "Prior work and reproducibility", 22, bold=True)
    paragraph(fig, .535, .149, .386,
              "Rixner et al. (ISCA 2000) study DRAM scheduling. Bodík and Gupta (PLDI 1997) establish conditional elimination via slicing. "
              "The open contribution is a usable simulator-specific effect contract.", 18)
    text(fig, .535, .106, "Article and source map", 19, color=TEAL, bold=True, url=f"{FILES}/article.md")
    text(fig, .535, .090, "Claim-to-evidence table", 19, color=TEAL, bold=True, url=f"{FILES}/claims.md")
    text(fig, .535, .074, "Raw paired analysis and scripts", 19, color=TEAL, bold=True, url=FORK)
    text(fig, .049, .031, "Source checkpoint dcfee51  ·  Archived timing analysis and new bounded derivation",
         16.5, color=MUTED)

    if preview:
        fig.savefig(preview, dpi=65)
    fig.savefig(output, metadata={"Title": "Exact acceleration inside busy DRAM scheduling cycles",
                                 "Author": "Jeffrey Chang", "CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    make_poster(args.output, args.preview)
