"""Builds all report and slide charts as PNG files in build/charts/.

Charts use a multi-colour palette (the documents themselves stay navy + faint blue).
Each brand keeps the same colour in every chart.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = os.path.join(os.path.dirname(__file__), "charts")
os.makedirs(OUT, exist_ok=True)

INK = "#262626"
GREY = "#8C8C8C"
LIGHT = "#E3E8EF"
NAVY = "#1F3A5F"
# chart palette: navy, teal, amber, coral, violet, sky, slate
PAL = ["#1F3A5F", "#2A9D8F", "#E9A23B", "#D1605E", "#7B6FB0", "#5C8DC9", "#6B7785"]
BRAND = {"Nike": "#D1605E", "ASICS": "#1F3A5F", "adidas": "#3D3D3D", "Puma": "#2A9D8F",
         "Skechers": "#E9A23B", "Decathlon": "#5C8DC9", "Campus": "#7B6FB0"}

plt.rcParams.update({
    "font.family": "Carlito", "font.size": 11, "axes.edgecolor": "#B5B5B5",
    "axes.labelcolor": INK, "xtick.color": INK, "ytick.color": INK,
    "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.titlesize": 12,
    "axes.labelsize": 11, "xtick.labelsize": 10.5, "ytick.labelsize": 10.5,
})


def brand_of(label):
    for b in BRAND:
        if b.lower() in label.lower() or (b == "Decathlon" and "kiprun" in label.lower()):
            return b
    return None


def save(fig, name):
    fig.savefig(os.path.join(OUT, name + ".png"), dpi=200, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def hbar_clean(ax):
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.grid(axis="x", color="#EEEEEE", lw=0.8)
    ax.set_axisbelow(True)


def brand_revenue():
    data = [("Decathlon India (FY26)", 4478), ("adidas India (FY25)", 3259), ("Puma India (2026)", 3200),
            ("Skechers South Asia", 1971), ("Nike India (FY25)", 1380), ("ASICS India (est.)", 430)][::-1]
    fig, ax = plt.subplots(figsize=(7.2, 3.6))
    bars = ax.barh([d[0] for d in data], [d[1] for d in data], color=[BRAND[brand_of(n)] for n, _ in data], height=0.62)
    for b, (n, v) in zip(bars, data):
        ax.text(v + 60, b.get_y() + b.get_height() / 2, f"Rs {v:,} cr", va="center", fontsize=10,
                color=INK, fontweight="bold" if "Nike" in n else "normal")
    ax.set_xlim(0, 5400)
    ax.set_xlabel("Revenue, Rs crore (all categories)")
    hbar_clean(ax)
    save(fig, "brand_revenue")


def tmm():
    yrs = ["2019", "2024", "2025", "2026"]
    vals = [47000, 59000, 65000, 69000]
    fig, ax = plt.subplots(figsize=(7.2, 3.2))
    bars = ax.bar(yrs, vals, color=[PAL[5], PAL[1], PAL[2], PAL[3]], width=0.55)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 1200, f"{v/1000:.0f}k+", ha="center", fontsize=11, fontweight="bold", color=INK)
    ax.plot(yrs, vals, color=NAVY, lw=1.2, marker="o", ms=4, zorder=3)
    ax.set_ylim(0, 80000)
    ax.set_ylabel("Registered runners")
    ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, _: f"{int(x/1000)}k"))
    ax.grid(axis="y", color="#EEEEEE", lw=0.8); ax.set_axisbelow(True)
    save(fig, "tmm")


def price_ladder():
    items = [
        ("Decathlon Jogflow 150", 1999), ("Nike Vegam Run", 3795), ("Kiprun Kipcore", 4999), ("Kiprun Kipride", 9999),
        ("ASICS Novablast 5 (Amazon)", 12000), ("Nike Pegasus 42", 12995), ("ASICS Gel-Cumulus 28", 12999),
        ("Nike Vomero 18", 13295), ("adidas Adizero EVO SL", 15999), ("ASICS Novablast 6", 15999),
        ("Nike Pegasus Premium", 19295), ("Kiprun Kipstorm Elite", 19999)]
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.barh([i[0] for i in items], [i[1] for i in items], color=[BRAND[brand_of(i[0])] for i in items], height=0.62)
    for y, i in enumerate(items):
        ax.text(i[1] + 200, y, f"Rs {i[1]:,}", va="center", fontsize=9.5)
    ax.axvline(2500, color=GREY, ls="--", lw=1)
    ax.text(2650, len(items) - 0.45, "GST 5% below Rs 2,500  |  18% above", fontsize=9, color=GREY)
    ax.set_xlim(0, 23500)
    ax.set_xlabel("India MRP (Rs), November 2026 (indicative)")
    used = ["Nike", "ASICS", "adidas", "Decathlon"]
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=BRAND[b]) for b in used], used, loc="lower right", frameon=False, fontsize=10)
    hbar_clean(ax)
    save(fig, "price_ladder")


PERCEPTUAL = {  # brand: (core trainer MRP Rs, provisional credibility 1-10)
    "Nike (Pegasus)": (12995, 8.4), "Nike Vegam Run": (3795, 6.0), "ASICS": (12999, 8.8),
    "adidas": (15999, 7.8), "Puma": (9000, 6.2), "Skechers": (7000, 4.8),
    "Decathlon Kiprun": (4999, 6.6), "Campus": (1500, 3.2),
}


def perceptual(data=PERCEPTUAL, name="perceptual"):
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    ax.add_patch(FancyBboxPatch((1200, 6.3), 5600, 3.3, boxstyle="round,pad=0.1", fc="#E8EFF8", ec="none", zorder=0))
    ax.text(1500, 9.3, "Open space:\naffordable + credible", fontsize=10, color=NAVY, fontweight="bold", va="top")
    for b, (p, c) in data.items():
        col = BRAND[brand_of(b)]
        ax.scatter(p, c, s=190, color=col, zorder=3, edgecolor="white", linewidth=1.5)
        ax.annotate(b, (p, c), xytext=(8, 6), textcoords="offset points", fontsize=10)
    ax.axhline(6, color="#D5D5D5", lw=1)
    ax.axvline(8000, color="#D5D5D5", lw=1)
    ax.set_xlim(0, 18500); ax.set_ylim(2, 10)
    ax.set_xlabel("Price level: India MRP of core running shoe (Rs)  →  higher")
    ax.set_ylabel("Perceived running-performance credibility (1-10)")
    save(fig, name)


def plc():
    import numpy as np
    x = np.linspace(0, 10, 300)
    y = 1 / (1 + np.exp(-(x - 3.5) * 1.3)) * (1 - 0.35 / (1 + np.exp(-(x - 8.5) * 1.6)))
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    stages = [(0, 2.2, "Introduction"), (2.2, 5.3, "Growth"), (5.3, 8.3, "Maturity"), (8.3, 10, "Decline")]
    for (a, b, lab), col in zip(stages, ["#E8EFF8", "#E3F2EF", "#FBF0DC", "#F8E4E3"]):
        ax.axvspan(a, b, color=col, zorder=0)
        ax.text((a + b) / 2, -0.13, lab, ha="center", fontsize=10, color=INK)
    ax.plot(x, y, color=NAVY, lw=2.2)
    pts = [(1.2, "Vegam Run", PAL[3]), (3.4, "Running category (India)", PAL[1]), (4.4, "Vomero", PAL[2]),
           (6.6, "Pegasus", PAL[0]), (5.6, "Super shoes", PAL[4])]
    for xv, lab, col in pts:
        yv = float(np.interp(xv, x, y))
        ax.scatter(xv, yv, s=90, color=col, zorder=3, edgecolor="white")
        ax.annotate(lab, (xv, yv), xytext=(-10, 12), textcoords="offset points", fontsize=10)
    ax.set_xticks([]); ax.set_yticks([])
    ax.set_xlim(0, 10); ax.set_ylim(-0.2, 1.15)
    ax.set_xlabel("Time"); ax.set_ylabel("Sales")
    save(fig, "plc")


INITIATIVES = ["Genuine Swoosh", "First 5K with Vegam", "NRC City Crews", "Fit Lab",
               "Ambassador + After Dark", "Trade-Up credit", "Marathon-season burst"]
ICOL = dict(zip(INITIATIVES, PAL))


def budget():
    items = [("First 5K with Vegam", 9.0), ("Ambassador + After Dark", 9.5), ("Marathon-season burst", 8.0),
             ("NRC City Crews", 6.0), ("Fit Lab", 5.5), ("Trade-Up credit", 4.0), ("Genuine Swoosh", 3.0)]
    items.sort(key=lambda t: t[1])
    fig, ax = plt.subplots(figsize=(7.2, 3.4))
    ax.barh([i[0] for i in items], [i[1] for i in items], color=[ICOL[i[0]] for i in items], height=0.6)
    for y, i in enumerate(items):
        ax.text(i[1] + 0.15, y, f"Rs {i[1]:.1f} cr", va="center", fontsize=10)
    ax.set_xlim(0, 11.5)
    ax.set_xlabel("Assumed budget, Rs crore (total Rs 45 crore)")
    hbar_clean(ax)
    save(fig, "budget")


def gantt():
    months = ["Dec", "Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec", "Jan"]
    rows = [("Genuine Swoosh", 1, 7), ("First 5K with Vegam", 1, 5), ("NRC City Crews", 2, 12),
            ("Fit Lab", 3, 9), ("Ambassador + After Dark", 4, 13), ("Trade-Up credit", 6, 12),
            ("Marathon-season burst", 11, 14)]
    fig, ax = plt.subplots(figsize=(7.4, 3.4))
    for xv in range(15):
        ax.axvline(xv, color="#EEEEEE", lw=0.6, zorder=0)
    for i, (n, s, e) in enumerate(rows[::-1]):
        ax.barh(i, e - s, left=s, color=ICOL[n], height=0.55)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]])
    ax.set_xticks([i + 0.5 for i in range(14)]); ax.set_xticklabels(months, fontsize=9.5)
    ax.set_xlim(0, 14)
    ax.text(0.5, -1.5, "2026", fontsize=9, color=GREY); ax.text(1.5, -1.5, "2027 →", fontsize=9, color=GREY)
    ax.spines["left"].set_visible(False); ax.tick_params(axis="y", length=0)
    save(fig, "gantt")


def timeline():
    ev = [("1995-96", "Licence with Sierra\n(SSIPL)"), ("1998", "First Nike store,\nNew Delhi"),
          ("2000s", "Wholly owned\nIndian subsidiary"), ("2017-19", "Partners cut\n~350 to ~150"),
          ("May 2025", "After Dark Tour\nMumbai 10K"), ("Feb 2026", "nike.com India\nrun by Nykaa"),
          ("Nov 2026", "Vegam Run\nlaunch")]
    cols = [PAL[0], PAL[5], PAL[4], PAL[6], PAL[1], PAL[2], PAL[3]]
    fig, ax = plt.subplots(figsize=(7.6, 2.5))
    ax.axhline(0, color="#9AA5B1", lw=1.5)
    for i, ((d, t), col) in enumerate(zip(ev, cols)):
        ax.scatter(i, 0, s=110, color=col, zorder=3, edgecolor="white")
        up = i % 2 == 0
        ax.text(i, 0.35 if up else -0.35, d, ha="center", va="bottom" if up else "top", fontsize=10, fontweight="bold", color=col)
        ax.text(i, 0.85 if up else -0.85, t, ha="center", va="bottom" if up else "top", fontsize=9, color=INK)
    ax.set_xlim(-0.6, len(ev) - 0.4); ax.set_ylim(-2.1, 2.1)
    ax.axis("off")
    save(fig, "timeline")


def channels():
    fig, ax = plt.subplots(figsize=(7.4, 3.6))
    ax.axis("off"); ax.set_xlim(0, 10); ax.set_ylim(0, 6)

    def box(x, y, w, h, t, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.05", fc=fc, ec="none"))
        ax.text(x + w / 2, y + h / 2, t, ha="center", va="center", fontsize=9.5, color="white", fontweight="bold")

    box(3.5, 4.7, 3, 0.9, "NIKE, Inc. / Nike India\n(product, brand, pricing)", NAVY)
    mids = [(0.0, "Retail partners\n(franchise EBOs)", PAL[1]), (2.55, "MBOs & sports\nstores", PAL[2]),
            (5.1, "Nykaa-run nike.com\n(from Feb 2026)", PAL[4]), (7.65, "Marketplaces:\nFlipkart, Myntra, Ajio", PAL[5])]
    for x, t, col in mids:
        box(x, 2.6, 2.3, 1.0, t, col)
        ax.annotate("", xy=(x + 1.15, 3.6), xytext=(5, 4.7), arrowprops=dict(arrowstyle="->", color=GREY))
        ax.annotate("", xy=(5, 1.2), xytext=(x + 1.15, 2.6), arrowprops=dict(arrowstyle="->", color=GREY))
    box(3.0, 0.3, 4, 0.9, "Indian runner / buyer", PAL[3])
    ax.text(9.9, 0.05, "Quick commerce: not confirmed for Nike", ha="right", fontsize=8.5, color=GREY)
    save(fig, "channels")


def sources():
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from refs import REFS
    groups = {}
    for v in REFS.values():
        t = v[3]
        if t.startswith("Company official (other)"):
            t = "Company official"
        key = {"Company official": "Nike official", "Competitor official": "Competitor official",
               "Government": "Government / regulator"}.get(t)
        if key is None:
            tl = t.lower()
            if "report" in tl or "vendor" in tl:
                key = "Industry reports / data"
            elif "blog" in tl or "partner" in tl:
                key = "Specialist blogs / other"
            elif "organiser" in tl or "museum" in tl:
                key = "Archives / event organisers"
            else:
                key = "News & trade press"
        groups[key] = groups.get(key, 0) + 1
    items = sorted(groups.items(), key=lambda t: t[1])
    fig, ax = plt.subplots(figsize=(7.2, 3.0))
    ax.barh([i[0] for i in items], [i[1] for i in items], color=PAL[:len(items)][::-1], height=0.6)
    for y, i in enumerate(items):
        ax.text(i[1] + 0.3, y, str(i[1]), va="center", fontsize=10)
    ax.set_xlabel("Number of references")
    hbar_clean(ax)
    save(fig, "sources")


def build_all():
    for f in (brand_revenue, tmm, price_ladder, perceptual, plc, budget, gantt, timeline, channels, sources):
        f()


if __name__ == "__main__":
    build_all()
    print(sorted(os.listdir(OUT)))
