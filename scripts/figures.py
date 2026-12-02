"""Render the three manuscript figures from the published TSVs, with no network access."""
import os
os.environ.setdefault("SOURCE_DATE_EPOCH", "1796212800")
from common import ROOT, rows
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import StrMethodFormatter

plt.rcParams.update({"font.family":"DejaVu Sans","svg.fonttype":"none","svg.hashsalt":"spreadsheet-limits-v1",
                     "font.size":10,"axes.spines.right":False,"axes.spines.top":False,
                     "axes.labelcolor":"#293c44","xtick.color":"#405760","ytick.color":"#405760"})
DEST=ROOT/"paper/figures"
DEST.mkdir(exist_ok=True)
BLUE="#17646c"
GRAY="#78898e"
ORANGE="#a74824"


def write(fig,name):
    fig.savefig(DEST/(name+".svg"),format="svg",bbox_inches="tight",metadata={"Creator":"Hraness","Date":None})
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
wide.set_title("All 201 lengths",loc="left",weight="bold");wide.set_ylabel("Worksheets and text tables")
wide.set_xticks([65436,65536,65636])
detail.set_title("Eight lengths near the limit",loc="left",weight="bold")
detail.set_xticks([65534,65536,65538,65540])
for row in [65535,65536,65537,65538,65539]:
    y=next(int(i["tables"]) for i in r if int(i["last_filled_row"])==row)
    detail.text(row,y+4,str(y),ha="center",size=9,weight="bold",color=ORANGE if row==65536 else BLUE)
write(fig,"boundary")

r=rows(ROOT/"analysis/estimates.tsv")
fig,ax=plt.subplots(figsize=(8.1,3.45),layout="constrained")
for j,(name,color,mark,off) in enumerate([("first",BLUE,"o",.14),("both",ORANGE,"s",-.14)]):
    vals=[int(x[name+"_projection"]) for x in r];y=[4-i+off for i in range(len(r))]
    lower=[v-int(x[name+"_low"]) for v,x in zip(vals,r)];upper=[int(x[name+"_high"])-v for v,x in zip(vals,r)]
    ax.errorbar(vals,y,xerr=[lower,upper],fmt=mark,color=color,markersize=5,capsize=3,
                label=["First reader","Both original readers"][j])
ax.set_yticks(range(4,-1,-1),[x["limit"] for x in r]);ax.set_xlabel("Projected articles in the PMC inventory")
ax.grid(axis="x",color="#d9e3e4");ax.legend(loc="upper right",frameon=False);ax.set_xlim(0,1120)
ax.tick_params(length=0);ax.spines["left"].set_visible(False)
write(fig,"projection")

r=rows(ROOT/"analysis/periods.tsv")
fig,ax=plt.subplots(figsize=(7.6,2.85),layout="constrained")
for i,x in enumerate(r):
    rate=float(x["per_1000"]);ax.bar(i,rate,color=BLUE,width=.52)
    ax.text(i,rate+.13,f"{rate:.2f}",ha="center",weight="bold")
ax.set_xticks(range(4),[x["period"] for x in r]);ax.set_ylim(0,5.7);ax.set_ylabel("Probable losses per 1,000\narticles with a measured table");grid(ax)
write(fig,"periods")
