"""
Copper Price Trend Review, Jan 2022 to Sep 2026
------------------------------------------------
Reads monthly public data (data/monthly_raw.csv), computes trend statistics,
tests the price against macro drivers, saves charts and an Excel workbook.

Sources (all monthly averages, downloaded from FRED, St. Louis Fed):
  PCOPPUSDM  Global price of Copper, USD/metric ton  (IMF Primary Commodity Prices)
  PALUMUSDM  Global price of Aluminum, USD/metric ton (IMF Primary Commodity Prices)
  DTWEXBGS   Nominal Broad US Dollar Index, Jan 2006 = 100 (Federal Reserve), monthly avg
  FEDFUNDS   Effective Federal Funds Rate, % (Federal Reserve)

Run:  python copper_analysis.py
Needs: pandas, numpy, matplotlib, openpyxl
"""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

ROOT = Path(__file__).parent
DATA = ROOT / "data"
CHARTS = ROOT / "charts"
CHARTS.mkdir(exist_ok=True)

COPPER, USD, ALU = "#f47230", "#257de0", "#00b894"
INK, INK2, GRID = "#191919", "#666666", "#e7e7e7"

# ---------------------------------------------------------------- load
df = pd.read_csv(DATA / "monthly_raw.csv", parse_dates=["date"]).set_index("date")
cu = df["copper_usd_t"]

# ---------------------------------------------------------------- derived series
df["copper_mom_pct"] = cu.pct_change() * 100
df["copper_yoy_pct"] = cu.pct_change(12) * 100
df["copper_12m_ma"] = cu.rolling(12).mean()
df["copper_index"] = cu / cu.iloc[0] * 100
df["usd_index_rebased"] = df["usd_broad_index"] / df["usd_broad_index"].iloc[0] * 100
df["alu_index"] = df["aluminium_usd_t"] / df["aluminium_usd_t"].iloc[0] * 100
df["cu_al_ratio"] = cu / df["aluminium_usd_t"]
ret_cu = np.log(cu).diff()
ret_usd = np.log(df["usd_broad_index"]).diff()
df["roll12_corr_cu_usd"] = ret_cu.rolling(12).corr(ret_usd)

# ---------------------------------------------------------------- phases (from turning points in the data)
phases = [
    ("2022-01", "2022-03", "Post-COVID peak"),
    ("2022-03", "2022-07", "Fed tightening sell-off"),
    ("2022-07", "2024-02", "Range-bound, high rates"),
    ("2024-02", "2024-05", "2024 squeeze to $10k+"),
    ("2024-05", "2025-01", "Pullback, strong USD"),
    ("2025-01", "2026-09", "Supply-shock bull run"),
]
phase_rows = []
for a, b, name in phases:
    pa, pb = cu.loc[a].iloc[0], cu.loc[b].iloc[0]
    phase_rows.append({"phase": name, "from": a, "to": b,
                       "start_usd_t": round(pa), "end_usd_t": round(pb),
                       "change_pct": round((pb / pa - 1) * 100, 1)})
phase_df = pd.DataFrame(phase_rows)

# ---------------------------------------------------------------- summary stats
def max_drawdown(s):
    peak = s.cummax()
    dd = s / peak - 1
    trough = dd.idxmin()
    return dd.min() * 100, s.loc[:trough].idxmax(), trough

mdd, mdd_peak, mdd_trough = max_drawdown(cu)
years = (len(cu) - 1) / 12
beta = np.polyfit(ret_usd.dropna(), ret_cu.dropna(), 1)[0]
stats = {
    "first_month": cu.index[0].strftime("%b %Y"), "first_price": round(cu.iloc[0]),
    "last_month": cu.index[-1].strftime("%b %Y"), "last_price": round(cu.iloc[-1]),
    "total_change_pct": round((cu.iloc[-1] / cu.iloc[0] - 1) * 100, 1),
    "cagr_pct": round(((cu.iloc[-1] / cu.iloc[0]) ** (1 / years) - 1) * 100, 1),
    "low_month": cu.idxmin().strftime("%b %Y"), "low_price": round(cu.min()),
    "high_month": cu.idxmax().strftime("%b %Y"), "high_price": round(cu.max()),
    "max_drawdown_pct": round(mdd, 1),
    "max_drawdown_window": f"{mdd_peak:%b %Y} to {mdd_trough:%b %Y}",
    "annualised_vol_pct": round(ret_cu.std() * np.sqrt(12) * 100, 1),
    "yoy_latest_pct": round(df["copper_yoy_pct"].iloc[-1], 1),
    "corr_returns_cu_usd": round(ret_cu.corr(ret_usd), 2),
    "beta_cu_to_usd": round(beta, 2),
    "corr_returns_cu_alu": round(ret_cu.corr(np.log(df["aluminium_usd_t"]).diff()), 2),
    "corr_level_cu_fedfunds_2022_24": round(cu.loc[:"2024-12"].corr(df["fed_funds_pct"].loc[:"2024-12"]), 2),
    "corr_level_cu_fedfunds_2025_26": round(cu.loc["2025-01":].corr(df["fed_funds_pct"].loc["2025-01":]), 2),
    "cu_al_ratio_start": round(df["cu_al_ratio"].iloc[0], 2),
    "cu_al_ratio_end": round(df["cu_al_ratio"].iloc[-1], 2),
}
annual = cu.groupby(cu.index.year).mean().round(0).rename("avg_copper_usd_t").to_frame()
annual["yoy_pct"] = (annual["avg_copper_usd_t"].pct_change() * 100).round(1)
annual.index.name = "year"
(DATA / "summary_stats.json").write_text(json.dumps(stats, indent=2))
print(json.dumps(stats, indent=2)); print(phase_df.to_string(index=False)); print(annual)

# ---------------------------------------------------------------- driver timeline (desktop research)
events = pd.DataFrame([
    ("2022-03", "Macro", "Russia-Ukraine war; copper monthly average peaks at ~$10,230/t", "FRED PCOPPUSDM"),
    ("2022-03", "Macro", "Fed starts hiking (fed funds 0.08% in Feb 2022 to 5.33% by Aug 2023)", "FRED FEDFUNDS"),
    ("2022-04", "Demand", "Shanghai lockdowns hit Chinese activity; copper falls 26% Mar-Jul 2022", "FRED PCOPPUSDM; press reports"),
    ("2022-10", "Macro", "Broad US dollar index peaks at 127.5 (monthly avg)", "FRED DTWEXBGS"),
    ("2023-11", "Supply", "Cobre Panama mine ordered closed after court ruling", "Press reports (Reuters, Mining.com)"),
    ("2024-05", "Supply/Market", "Comex short squeeze; monthly average tops $10,100/t", "FRED PCOPPUSDM"),
    ("2024-09", "Macro", "Fed begins cutting rates", "FRED FEDFUNDS"),
    ("2025-05", "Supply", "Kamoa-Kakula (DRC) seismic event cuts output", "Mining.com 2026 outlook"),
    ("2025-09", "Supply", "Grasberg (Indonesia) mud rush; with Kamoa-Kakula removes ~600kt of 2026 mine supply (~2.5%)", "Scrapmonster 23 Sep 2026 (Sprott est.)"),
    ("2025-12", "Market", "LME up almost 40% in 2025, biggest annual gain since 2009", "Mining.com 2026 outlook"),
    ("2026-01", "Policy", "US tariff threat pulls metal into US: 730-830kt 'trapped' in US by Oct 2025", "Mining.com 2026 outlook"),
    ("2026-08", "Supply", "Global mine output -0.9% Jan-Aug 2026; Indonesia concentrate -29%, DRC -26%", "copper.com.au brief 12 Nov 2026 (ICSG data)"),
    ("2026-09", "Market", "Record highs: Comex ~$6.83/lb (23 Sep), LME 3M near $14,900/t", "Scrapmonster; investingLive 24 Nov 2026"),
    ("2026-10", "Balance", "ICSG forecasts refined surplus ~104kt (2026), ~368kt (2027)", "Mining Weekly 15 Oct 2026"),
    ("2026-11", "Policy/Macro", "Tariff odds fade after 3 Nov elections; hot CPI, Fed hike pricing; LME ~$11,860/t on 24 Nov, ~20% off peak", "copper.com.au; investingLive 24 Nov 2026"),
    ("2026-11", "Demand", "China: SHFE stocks lowest since Jan 2024, Yangshan premium at records", "copper.com.au; investingLive"),
], columns=["month", "driver", "event", "source"])
events.to_csv(DATA / "driver_timeline.csv", index=False)

# ---------------------------------------------------------------- charts
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.edgecolor": "#c2c2c2",
                     "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False})

def finish(ax, title, sub, fname):
    ax.set_title(title, loc="left", fontsize=13, color=INK, fontweight="bold", pad=22)
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=9, color=INK2)
    ax.xaxis.set_major_locator(mdates.YearLocator()); ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.figure.text(0.01, 0.01, "Source: IMF Primary Commodity Prices and Federal Reserve via FRED. Monthly averages.",
                   fontsize=7.5, color=INK2)
    ax.figure.tight_layout(rect=(0, 0.03, 1, 1))
    ax.figure.savefig(CHARTS / fname, dpi=160); plt.close(ax.figure)

# 1 price + 12m MA with annotations
fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(cu.index, cu, color=COPPER, lw=2, label="Copper, monthly avg")
ax.plot(df.index, df["copper_12m_ma"], color=INK2, lw=1.2, ls="--", label="12-month moving avg")
for m, txt, dy in [("2022-03", "War spike", 500), ("2022-07", "Fed hikes,\nChina lockdowns", -1400),
                   ("2024-05", "Comex squeeze", 500), ("2025-09", "Grasberg\nmud rush", 700),
                   ("2026-09", "Record\n$14,473", 300)]:
    x = pd.Timestamp(m + "-01"); y = cu.loc[x]
    ax.annotate(txt, (x, y), (x, y + dy), fontsize=8, color=INK, ha="center",
                arrowprops=dict(arrowstyle="-", color=INK2, lw=0.7))
    ax.plot(x, y, "o", ms=5, color=COPPER, mec="white", mew=1.5)
ax.set_ylabel("USD per metric ton"); ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
ax.set_ylim(6500, 15800); ax.legend(frameon=False, loc="upper left")
finish(ax, "Copper price, Jan 2022 to Sep 2026", "USD/t, monthly average, with 12-month moving average", "01_copper_price.png")

# 2 indexed copper vs USD vs aluminium (one axis)
fig, ax = plt.subplots(figsize=(10, 5))
ax.axhline(100, color="#c2c2c2", lw=1)
for col, c, lab in [("copper_index", COPPER, "Copper"), ("alu_index", ALU, "Aluminium"), ("usd_index_rebased", USD, "US dollar (broad)")]:
    ax.plot(df.index, df[col], color=c, lw=2, label=lab)
    ax.text(df.index[-1] + pd.Timedelta(days=20), df[col].iloc[-1], f"{lab} {df[col].iloc[-1]:.0f}", color=INK, fontsize=8, va="center")
ax.set_ylabel("Index, Jan 2022 = 100"); ax.legend(frameon=False, loc="upper left")
ax.set_xlim(df.index[0], df.index[-1] + pd.Timedelta(days=330))
finish(ax, "Copper vs aluminium vs the US dollar", "Rebased to Jan 2022 = 100", "02_indexed_drivers.png")

# 3 YoY bars
fig, ax = plt.subplots(figsize=(10, 4.5))
y = df["copper_yoy_pct"].dropna()
ax.bar(y.index, y, width=24, color=[COPPER if v >= 0 else "#84b9f3" for v in y])
ax.axhline(0, color="#c2c2c2", lw=1); ax.set_ylabel("% change vs same month last year")
finish(ax, "Copper year-on-year change", "Orange = higher than a year earlier, blue = lower", "03_copper_yoy.png")

# 4 rolling corr with USD
fig, ax = plt.subplots(figsize=(10, 4.5))
rc = df["roll12_corr_cu_usd"].dropna()
ax.plot(rc.index, rc, color=USD, lw=2); ax.axhline(0, color="#c2c2c2", lw=1); ax.set_ylim(-1, 1)
ax.set_ylabel("Correlation of monthly returns")
finish(ax, "Copper vs US dollar: rolling 12-month correlation",
       f"Negative = copper falls when the dollar rises. Full-period correlation {stats['corr_returns_cu_usd']}", "04_rolling_corr_usd.png")

# 5 fed funds vs copper: small multiples (no dual axis)
fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
a1.plot(cu.index, cu, color=COPPER, lw=2); a1.set_ylabel("Copper USD/t")
a1.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("{x:,.0f}"))
a2.plot(df.index, df["fed_funds_pct"], color=INK2, lw=2); a2.set_ylabel("Fed funds %")
finish(a1, "Copper and US interest rates", "Hikes in 2022 capped copper; cuts from Sep 2024 coincided with the rally", "05_rates.png")

# ---------------------------------------------------------------- Excel workbook
from openpyxl import Workbook
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

wb = Workbook()
hdr_fill, hdr_font = PatternFill("solid", fgColor="B5562A"), Font(bold=True, color="FFFFFF")

def write_table(ws, frame, start_row=1):
    for j, c in enumerate(frame.columns, 1):
        cell = ws.cell(start_row, j, c); cell.fill, cell.font = hdr_fill, hdr_font
        ws.column_dimensions[get_column_letter(j)].width = max(14, len(str(c)) + 2)
    for i, row in enumerate(frame.itertuples(index=False), start_row + 1):
        for j, v in enumerate(row, 1):
            ws.cell(i, j, None if (isinstance(v, float) and np.isnan(v)) else v)
    ws.freeze_panes = ws.cell(start_row + 1, 1)

ws = wb.active; ws.title = "README"
for r, line in enumerate([
    "Copper Price Trend Review, Jan 2022 to Sep 2026",
    "",
    "Sheets: Data (monthly series + Excel formulas), Analysis (stats, phases, annual), Drivers (event timeline + sources), Charts",
    "Copper / Aluminium: IMF Primary Commodity Prices via FRED (PCOPPUSDM, PALUMUSDM), USD per metric ton, monthly average",
    "US dollar: Nominal Broad US Dollar Index via FRED (DTWEXBGS), monthly average of daily data",
    "Rates: Effective Federal Funds Rate via FRED (FEDFUNDS), %",
    "Latest observation: Sep 2026 (FRED, retrieved 27 Nov 2026). Oct/Nov 2026 market levels in the Drivers sheet come from press reports.",
    "Analysis script: copper_analysis.py",
], 1):
    ws.cell(r, 1, line).font = Font(bold=(r == 1), size=14 if r == 1 else 11)
ws.column_dimensions["A"].width = 120

ws = wb.create_sheet("Data")
base = df[["copper_usd_t", "aluminium_usd_t", "usd_broad_index", "fed_funds_pct"]].reset_index()
base["date"] = base["date"].dt.date
write_table(ws, base)
for c, h in zip("FGHI", ["copper_mom_pct", "copper_yoy_pct", "copper_12m_ma", "cu_al_ratio"]):
    cell = ws[f"{c}1"]; cell.value = h; cell.fill, cell.font = hdr_fill, hdr_font
    ws.column_dimensions[c].width = 16
n = len(base) + 1
for r in range(2, n + 1):
    if r > 2: ws[f"F{r}"] = f"=B{r}/B{r-1}-1"
    if r > 13: ws[f"G{r}"] = f"=B{r}/B{r-12}-1"
    if r > 12: ws[f"H{r}"] = f"=AVERAGE(B{r-11}:B{r})"
    ws[f"I{r}"] = f"=B{r}/C{r}"
    ws[f"A{r}"].number_format = "mmm yyyy"
    for c in "BCH": ws[f"{c}{r}"].number_format = "#,##0"
    for c in "FG": ws[f"{c}{r}"].number_format = "0.0%"
    ws[f"I{r}"].number_format = "0.00"

ws = wb.create_sheet("Analysis")
ws["A1"] = "Summary statistics"; ws["A1"].font = Font(bold=True, size=13)
for i, (k, v) in enumerate(stats.items(), 2):
    ws.cell(i, 1, k); ws.cell(i, 2, v)
ws["A22"] = "Live check (formulas on Data sheet)"; ws["A22"].font = Font(bold=True)
ws["A23"], ws["B23"] = "Period high", f"=MAX(Data!B2:B{n})"
ws["A24"], ws["B24"] = "Period low", f"=MIN(Data!B2:B{n})"
ws["A25"], ws["B25"] = "Correlation copper vs USD (levels)", f"=CORREL(Data!B2:B{n},Data!D2:D{n})"
ws["A26"], ws["B26"] = "Correlation copper vs aluminium (levels)", f"=CORREL(Data!B2:B{n},Data!C2:C{n})"
ws["A28"] = "Market phases"; ws["A28"].font = Font(bold=True, size=13)
write_table(ws, phase_df, start_row=29)
ws["A38"] = "Annual averages"; ws["A38"].font = Font(bold=True, size=13)
write_table(ws, annual.reset_index(), start_row=39)
ws.column_dimensions["A"].width = 34; ws.column_dimensions["B"].width = 22

ws = wb.create_sheet("Drivers")
write_table(ws, events)
ws.column_dimensions["C"].width = 95; ws.column_dimensions["D"].width = 45

ws = wb.create_sheet("Charts")
d = wb["Data"]
lc = LineChart(); lc.title = "Copper price, USD/t (monthly avg)"; lc.height, lc.width = 9, 22
lc.add_data(Reference(d, min_col=2, min_row=1, max_row=n), titles_from_data=True)
lc.add_data(Reference(d, min_col=8, min_row=1, max_row=n), titles_from_data=True)
lc.set_categories(Reference(d, min_col=1, min_row=2, max_row=n))
lc.series[0].graphicalProperties.line.solidFill = "F47230"; lc.series[1].graphicalProperties.line.solidFill = "666666"
lc.x_axis.number_format = "mmm yy"
ws.add_chart(lc, "A1")
bc = BarChart(); bc.title = "Copper YoY change"; bc.height, bc.width = 8, 22
bc.add_data(Reference(d, min_col=7, min_row=1, max_row=n), titles_from_data=True)
bc.set_categories(Reference(d, min_col=1, min_row=2, max_row=n))
bc.series[0].graphicalProperties.solidFill = "F47230"
ws.add_chart(bc, "A20")
for i, f in enumerate(["01_copper_price.png", "02_indexed_drivers.png", "04_rolling_corr_usd.png"]):
    img = XLImage(CHARTS / f); img.width, img.height = 800, 400
    ws.add_image(img, f"N{1 + i * 22}")

out = ROOT / "Copper_Price_Trend_Review_2022_2026.xlsx"
wb.save(out); print("saved", out)
