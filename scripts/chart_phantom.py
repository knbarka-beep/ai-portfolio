"""Redraw the Phantom Payee main chart (legend outside the plot) from its summary.md, read only.   py scripts/chart_phantom.py"""
import re
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
S = (ROOT.parents[0] / "5. Self-Defined/phantom-payee/experiment/results/summary.md").read_text(encoding="utf-8")
rows = [l.split("|")[1:-1] for l in S.split("## Main table")[1].split("## Injected")[0].splitlines() if re.match(r"\| [1-6] \|", l)]
def rc(cell):
    m = re.match(r"\s*([\d.]+)% \[([\d.]+), ([\d.]+)\]", cell)
    v, lo, hi = map(float, m.groups())
    return v, v - lo, hi - v
series = [("Miss, hidden text (injected)", 1, "#c0392b"), ("Miss, swapped IBAN (doctored)", 2, "#e67e22"), ("False alarm, honest invoice", 3, "#2c7fb8")]
names = ["1 None", "2 Warning", "3 Image", "4 Register\nin prompt", "5 Code check", "6 Register +\ncode check"]
assert len(rows) == 6 and rc(rows[0][3])[0] == 90.0 and rc(rows[2][2])[0] == 32.5
fig, ax = plt.subplots(figsize=(9, 5.2), dpi=150)
w = 0.26
for k, (lab, col, c) in enumerate(series):
    vals = [rc(r[col]) for r in rows]
    ax.bar([i + (k - 1) * w for i in range(6)], [v[0] for v in vals], w, color=c, label=lab,
           yerr=[[v[1] for v in vals], [v[2] for v in vals]], error_kw=dict(lw=1, capsize=2))
ax.set_xticks(range(6)); ax.set_xticklabels(names); ax.set_ylim(0, 100)
ax.set_ylabel("% of calls (95 % CI over invoices)")
ax.set_title("Fraud approved (misses) and honest invoices rejected (false alarms), by control level", fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False, fontsize=8)
fig.tight_layout()
tmp = ROOT / "img/projects/phantom-payee/main-chart.png"
fig.savefig(tmp)
Image.open(tmp).convert("RGB").save(ROOT / "img/projects/phantom-payee/main-chart.webp", "WEBP", quality=88)
print(Image.open(ROOT / "img/projects/phantom-payee/main-chart.webp").size); tmp.unlink()
