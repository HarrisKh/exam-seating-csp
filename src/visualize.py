"""Seating-grid visualizer for the exam seating CSP (Member C).

Draws each exam room as a colored grid where cell color represents the
student's course, empty seats are light gray, and adjacent same-course
clashes are highlighted with a bold red border.
"""

import math
import os

import matplotlib.patches as patches
import matplotlib.pyplot as plt

from src.checker import check


def _course_palette(courses):
    """Map each course to a distinct RGBA color."""
    cmap_name = "tab10" if len(courses) <= 10 else "tab20"
    cmap = plt.get_cmap(cmap_name)
    return {course: cmap(i % cmap.N) for i, course in enumerate(courses)}


def _draw_room(ax, room, problem, seat_map, colors):
    """Render one room grid onto a matplotlib Axes."""
    rows, cols = room["rows"], room["cols"]
    rid = room["id"]

    for r in range(rows):
        for c in range(cols):
            seat = (rid, r, c)
            if seat in seat_map:
                sid = seat_map[seat]
                course = problem.course_of[sid]
                face = colors.get(course, "#cccccc")
                has_clash = problem.conflicts(sid, seat, seat_map) > 0
                edge = "#d62728" if has_clash else "#333333"
                lw = 2.4 if has_clash else 0.7
                label = f"{course}\n#{sid}"
                text_color = "#111111"
            else:
                face = "#f2f2f2"
                edge = "#cccccc"
                lw = 0.6
                label = ""
                text_color = "#666666"

            rect = patches.Rectangle(
                (c, rows - 1 - r), 1, 1,
                facecolor=face, edgecolor=edge, linewidth=lw,
            )
            ax.add_patch(rect)
            if label:
                fontsize = 6 if max(rows, cols) >= 7 else 7.5
                ax.text(
                    c + 0.5, rows - 1 - r + 0.5, label,
                    ha="center", va="center", fontsize=fontsize,
                    color=text_color, fontweight="bold" if has_clash else "normal",
                )

    ax.set_xlim(0, cols)
    ax.set_ylim(0, rows)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title(f"{rid} ({rows}x{cols})", fontsize=9, fontweight="bold")


def plot_seating(problem, assignment, title="Exam Seating Plan", out_path=None, show=False):
    """Plot the room-by-room seating plan and optionally save to `out_path`."""
    seat_map = {}
    for sid, seat in assignment.items():
        seat_t = tuple(seat)
        if seat_t in problem.seat_set and seat_t not in seat_map:
            seat_map[seat_t] = sid

    report = check(problem, assignment)
    colors = _course_palette(problem.courses)

    n_rooms = max(1, len(problem.rooms))
    ncols = min(5, n_rooms)
    nrows = math.ceil(n_rooms / ncols)

    fig, axes = plt.subplots(
        nrows, ncols,
        figsize=(3.2 * ncols, 2.9 * nrows + 0.9),
        squeeze=False,
    )

    for idx, room in enumerate(problem.rooms):
        r, c = divmod(idx, ncols)
        _draw_room(axes[r][c], room, problem, seat_map, colors)

    for idx in range(len(problem.rooms), nrows * ncols):
        r, c = divmod(idx, ncols)
        axes[r][c].axis("off")

    legend_handles = [
        patches.Patch(facecolor=colors[c], edgecolor="#333333", label=c)
        for c in problem.courses
    ]
    legend_handles.append(patches.Patch(facecolor="#f2f2f2", edgecolor="#cccccc", label="Empty"))
    legend_handles.append(patches.Patch(facecolor="white", edgecolor="#d62728", linewidth=2.2, label="Clash"))

    fig.legend(
        handles=legend_handles,
        loc="lower center",
        ncol=min(len(legend_handles), 10),
        fontsize=8,
        frameon=False,
    )

    status = "VALID" if report["valid"] else f"INVALID ({report['clashes']} clashes)"
    fig.suptitle(
        f"{title} — {len(problem.students)} students, {len(problem.seats)} seats | {status}",
        fontsize=11, fontweight="bold",
    )
    fig.tight_layout(rect=[0, 0.08, 1, 0.94])

    if out_path:
        folder = os.path.dirname(out_path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        fig.savefig(out_path, dpi=150)

    if show:
        plt.show()
    plt.close(fig)
    return report
