"""Cover and logo: a retention curve with a replay peak, landing in a CSV."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pathlib import Path
import math

OUT = Path(__file__).parent / "img"
INK, MUTED, LINE, BG = "#111111", "#555555", "#d9dde3", "#fdfdfc"
BLUE, ORANGE, AQUA, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#8a94a3"
for fam in ("Inter", "DejaVu Sans"):
    try:
        matplotlib.font_manager.findfont(fam, fallback_to_default=False); plt.rcParams["font.family"] = fam; break
    except ValueError:
        pass


def curve_points(n=100):
    """A typical retention curve: intro drop, plateau, replay peak, tail."""
    pts = []
    for i in range(n + 1):
        x = i / n
        y = 0.98 * math.exp(-2.6 * x) + 0.10
        y += 0.16 * math.exp(-((x - 0.62) ** 2) / 0.0012)   # replay peak
        y += 0.05 * math.exp(-((x - 0.30) ** 2) / 0.004)    # held stretch
        pts.append((x, min(y, 1.0)))
    return pts


def curve_mark(ax, x, y, w, h, lw=5):
    """Axes and a falling curve; the peak dot in orange."""
    ax.plot([x, x], [y, y + h], color=INK, lw=lw, solid_capstyle="round")
    ax.plot([x, x + w], [y, y], color=INK, lw=lw, solid_capstyle="round")
    pts = curve_points()
    xs = [x + 0.08 * w + 0.88 * w * px for px, _ in pts]
    ys = [y + 0.10 * h + 0.85 * h * py for _, py in pts]
    ax.plot(xs, ys, color=BLUE, lw=lw * 0.9, solid_capstyle="round")
    peak = max(range(len(pts)), key=lambda i: pts[i][1] if pts[i][0] > 0.4 else 0)
    ax.plot([xs[peak]], [ys[peak]], "o", color=ORANGE, ms=lw * 2.6)


TEXT = {
    "": dict(tag="The retention curve of\nevery video on your channel",
             sub="from the official Analytics API,\nstraight into CSV",
             peak="replay peak", held="held here",
             foot="official API · read-only scopes · quota-aware resume · no database"),
    ".pt-BR": dict(tag="A curva de retenção de\ntodos os vídeos do seu canal",
                   sub="pela API oficial de Analytics,\ndireto para CSV",
                   peak="pico de replay", held="segurou aqui",
                   foot="API oficial · escopos de leitura · retomada por quota · sem banco de dados"),
}

OUT.mkdir(parents=True, exist_ok=True)
for suf, t in TEXT.items():
    fig = plt.figure(figsize=(11, 5.6), dpi=110)
    fig.patch.set_facecolor(BG)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 110); ax.set_ylim(0, 56); ax.axis("off")
    # brand
    curve_mark(ax, 5, 40.5, 9, 9.5, lw=4.5)
    ax.text(16.5, 45.2, "youtube-retention-csv", fontsize=24, weight="bold", color=INK, va="center")
    ax.text(5, 32.5, t["tag"], fontsize=15.5, color=INK, va="center", linespacing=1.25)
    ax.text(5, 24.8, t["sub"], fontsize=11.5, color=MUTED, va="center", linespacing=1.3)
    # curve card
    cx, cy, cw, ch = 46, 8, 36, 33
    ax.add_patch(FancyBboxPatch((cx, cy), cw, ch, boxstyle="round,pad=0,rounding_size=1.4",
                                fc="white", ec=LINE, lw=1.2))
    px0, py0, pw, ph = cx + 4, cy + 5, cw - 8, ch - 11
    ax.plot([px0, px0], [py0, py0 + ph], color=LINE, lw=1.2)
    ax.plot([px0, px0 + pw], [py0, py0], color=LINE, lw=1.2)
    pts = curve_points()
    xs = [px0 + pw * px for px, _ in pts]
    ys = [py0 + ph * py for _, py in pts]
    ax.fill_between(xs, py0, ys, color=BLUE, alpha=0.10)
    ax.plot(xs, ys, color=BLUE, lw=2.6, solid_capstyle="round")
    peak = max(range(len(pts)), key=lambda i: pts[i][1] if pts[i][0] > 0.4 else 0)
    ax.plot([xs[peak]], [ys[peak]], "o", color=ORANGE, ms=9)
    ax.annotate(t["peak"], (xs[peak], ys[peak]), xytext=(xs[peak] - 2, ys[peak] + 5.5),
                fontsize=9.5, color=ORANGE, weight="bold",
                arrowprops=dict(arrowstyle="-", color=ORANGE, lw=1.1))
    held = min(range(len(pts)), key=lambda i: abs(pts[i][0] - 0.30))
    ax.plot([xs[held]], [ys[held]], "o", color=AQUA, ms=8)
    ax.annotate(t["held"], (xs[held], ys[held]), xytext=(xs[held] - 3, ys[held] + 6),
                fontsize=9.5, color=AQUA, weight="bold",
                arrowprops=dict(arrowstyle="-", color=AQUA, lw=1.1))
    ax.text(px0, cy + ch - 3.4, "watch_ratio", fontsize=8.5, color=MUTED, family="monospace")
    ax.text(px0 + pw, py0 - 3.2, "video_fraction", fontsize=8.5, color=MUTED,
            family="monospace", ha="right")
    # csv card
    mx, my = 86, 22
    ax.add_patch(FancyBboxPatch((mx, my), 21, 21, boxstyle="round,pad=0,rounding_size=1.4",
                                fc="white", ec=LINE, lw=1.2))
    ax.text(mx + 2, my + 18, "retention.csv", fontsize=10.5, weight="bold", color=INK,
            family="monospace")
    rows = [("video_id", "fraction", "watch"), ("dQw4w9Wg", "0.01", "0.95"),
            ("dQw4w9Wg", "0.62", "0.41"), ("a1B2c3D4", "0.30", "0.58")]
    for j, (a, b, c) in enumerate(rows):
        yy = my + 14.2 - j * 3.9
        col = MUTED if j == 0 else INK
        ax.text(mx + 2, yy, a, fontsize=8.2, color=col, family="monospace")
        ax.text(mx + 13.5, yy, b, fontsize=8.2, color=col, family="monospace", ha="right")
        ax.text(mx + 19, yy, c, fontsize=8.2, color=AQUA if j else MUTED,
                weight="bold" if j else "normal", family="monospace", ha="right")
    ax.add_patch(FancyArrowPatch((cx + cw + 1, 30), (mx - 0.5, 32), arrowstyle="-|>",
                                 mutation_scale=12, color=GRAY, lw=1.2,
                                 connectionstyle="arc3,rad=-0.2", linestyle=(0, (3, 2))))
    ax.text(5, 3.2, t["foot"], fontsize=8.6, color=MUTED)
    ax.text(105, 3.2, "github.com/CaiqueDourado", fontsize=8.6, color=MUTED, ha="right")
    fig.savefig(OUT / f"cover{suf}.png", facecolor=BG)
    plt.close(fig)

# logo (square, light background) for social preview / avatar
fig = plt.figure(figsize=(4, 4), dpi=128); fig.patch.set_facecolor(BG)
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 40); ax.set_ylim(0, 40); ax.axis("off")
curve_mark(ax, 7, 8, 26, 24, lw=7)
fig.savefig(OUT / "logo.png", facecolor=BG); plt.close(fig)
print("ok")
