"""Render the manuscript figures from the frozen tables and numerical replays, with no network access."""
import argparse
import json
from pathlib import Path
import os
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796212800")
from common import ROOT, rows
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter
from matplotlib import font_manager

# Outline the journal typeface so SVG importers never have to reconstruct
# rotated text, glyph positions or font metrics from the local system.
font_manager.fontManager.addfont(ROOT / "docs/fonts/STIXTwoText.ttf")
plt.rcParams.update({
    "font.family": "STIX Two Text", "font.size": 11, "svg.fonttype": "path",
    "svg.hashsalt": "spreadsheet-limits-v1", "pdf.fonttype": 42, "axes.spines.right": False,
    "axes.spines.top": False, "axes.labelcolor": "#192b32",
    "text.color": "#192b32", "xtick.color": "#35474d", "ytick.color": "#35474d",
})
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--pdf-dir", type=Path, help="write the same plots as vector PDFs with searchable labels")
args = parser.parse_args()
DEST = args.pdf_dir or ROOT / "paper/figures"
DEST.mkdir(parents=True, exist_ok=True)
BLUE="#17646c"
GRAY="#78898e"
ORANGE="#a74824"


def write(fig, name, description):
    metadata = {"Creator": "Hraness", "Title": description}
    if args.pdf_dir:
        fig.savefig(DEST / (name + ".pdf"), bbox_inches="tight", metadata=metadata)
    else:
        svg = DEST / (name + ".svg")
        fig.savefig(svg, bbox_inches="tight",
                    metadata={**metadata, "Date": None, "Description": description})
        svg.write_text("\n".join(line.rstrip() for line in svg.read_text(encoding="utf-8").splitlines()) + "\n", encoding="utf-8")
    plt.close(fig)


def grid(ax):
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#9fb0b3")
    ax.tick_params(length=0,pad=6)
    ax.grid(axis="y",color="#d9e3e4",linewidth=.65)
    ax.set_axisbelow(True)


r=rows(ROOT/"analysis/pileup.tsv")
fig,(wide,detail)=plt.subplots(1,2,figsize=(8.6,3.25),gridspec_kw={"width_ratios":[1,1.3]},layout="constrained")
for ax,keep in [(wide,r),(detail,[x for x in r if 65533<=int(x["last_filled_row"])<=65540])]:
    x=[int(i["last_filled_row"]) for i in keep]
    y=[int(i["tables"]) for i in keep]
    ax.bar(x,y,color=[ORANGE if n==65536 else BLUE for n in x],width=.83)
    ax.set_ylim(0,132);grid(ax)
    ax.set_xlabel("Last populated row")
    ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
wide.set_title("A   All 201 lengths",loc="left",weight="bold");wide.set_ylabel("Worksheets and text tables")
wide.set_xticks([65436,65536,65636])
detail.set_title("B   Eight lengths near the limit",loc="left",weight="bold")
detail.set_xticks([65534,65536,65538,65540])
for row in [65535,65536,65537,65538,65539]:
    y=next(int(i["tables"]) for i in r if int(i["last_filled_row"])==row)
    detail.text(row,y+4,str(y),ha="center",size=9,weight="bold",color=ORANGE if row==65536 else BLUE)
write(fig,"boundary","Table endings around the 65,536-row limit; 113 tables ended at the limit.")

r=rows(ROOT/"analysis/estimates.tsv")
fig,ax=plt.subplots(figsize=(8.1,3.45),layout="constrained")
for j,(name,color,mark,off) in enumerate([("first",BLUE,"o",.14),("both",ORANGE,"s",-.14)]):
    vals=[int(x[name+"_projection"]) for x in r];y=[4-i+off for i in range(len(r))]
    lower=[v-int(x[name+"_low"]) for v,x in zip(vals,r)];upper=[int(x[name+"_high"])-v for v,x in zip(vals,r)]
    ax.errorbar(vals,y,xerr=[lower,upper],fmt=mark,color=color,markersize=5,capsize=3,
                label=["First reader","Both original readers"][j])
ax.set_yticks(range(4,-1,-1),[x["limit"] for x in r]);ax.set_xlabel("Projected articles in the PMC inventory")
ax.grid(axis="x",color="#d9e3e4");ax.legend(loc="lower left",bbox_to_anchor=(0,1.02),ncol=2,borderaxespad=0,frameon=False);ax.set_xlim(0,1120)
ax.tick_params(length=0);ax.spines["left"].set_visible(False)
write(fig,"projection","Projected articles with probable loss and 95% sampling intervals under two review rules.")

r=rows(ROOT/"analysis/periods.tsv")
fig, ax = plt.subplots(figsize=(7.1, 2.65), layout="constrained")
rates = [float(row["per_1000"]) for row in r]
positions = range(len(r))
ax.barh(positions, rates, height=.48, color=BLUE)
ax.set_yticks(positions, [row["period"] for row in r])
ax.invert_yaxis()
ax.set_xlim(0, 5.65)
ax.set_xticks(range(6))
ax.set_xlabel("Probable losses per 1,000 articles with a measurable table")
ax.tick_params(length=0, pad=6)
ax.spines["left"].set_color("#697b7e")
ax.spines["bottom"].set_visible(False)
ax.grid(axis="x", color="#d9e3e4", linewidth=.65)
ax.set_axisbelow(True)
for position, rate in enumerate(rates):
    ax.text(rate + .09, position, f"{rate:.2f}", va="center")
write(fig, "periods", "Probable losses per 1,000 articles by publication period: " +
      "; ".join(f"{row['period']}, {rate:.2f}" for row, rate in zip(r, rates)) + ".")

# The two S8 terms that exceed the published BH cutoff under every full-input
# reconstruction. These ranges span compatible inputs and filters, not sampling error.
annotation = json.loads((ROOT / "analysis/citation-trace/ovarian/annotation-results.json").read_text())
filters = annotation["conditional_S8_enrichment"]["minimum_nonzero_cell_lines"]
by_filter = [{term["go"]: term for term in group["terms"]} for group in filters.values()]
robust = sorted(key for key in by_filter[0] if all(group[key]["full_bh_range"][0] > .01 for group in by_filter))
assert set(robust) == {"GO:0043627", "GO:0051346"}
fig, ax = plt.subplots(figsize=(8.1, 2.9), layout="constrained")
labels = []
for i, key in enumerate(robust):
    values = [group[key] for group in by_filter]
    labels.append(values[0]["term"].capitalize().replace("hydrolase activity", "hydrolase\nactivity"))
    low = min(row["full_bh_range"][0] for row in values)
    high = max(row["full_bh_range"][1] for row in values)
    ax.plot(values[0]["published_bh"], i, "o", color=BLUE, markersize=8, label="Published adjusted P" if i == 0 else None, zorder=3)
    ax.plot([low,high], [i,i], linewidth=5, solid_capstyle="round", color=ORANGE,
            label="Full-matrix range" if i == 0 else None, zorder=3)
ax.axvline(.01, linestyle="--", color=GRAY, linewidth=1.4)
ax.text(.0102, -.41, "Study cutoff", color="#465b61", fontsize=9, va="center")
ax.set_yticks(range(len(labels)), labels)
ax.set_xticks([.005, .01, .015, .02], ["0.005","0.010","0.015","0.020"])
ax.set_xlim(.003, .023)
ax.set_ylim(1.6, -.6)
ax.set_xlabel("Benjamini–Hochberg adjusted P")
grid(ax)
ax.legend(loc="lower left", bbox_to_anchor=(0,1.02), ncol=2, frameon=False, fontsize=9)
write(fig, "pathway-sensitivity", "Two reconstructed pathway ranges lie above the study cutoff of 0.01.")
