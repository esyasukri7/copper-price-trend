# Copper Price Trend Review (Jan 2022 to Sep 2026)

A market review of copper prices from January 2022 to September 2026. It covers 57 months of public price data, analysed in **Python** and **Excel** against supply, demand and macroeconomic drivers. The result is a one-page market review with key insights and a short outlook.

📄 **One-page review:** [PDF](docs/Copper_Market_Review.pdf) · [Web version](index.html)
📊 **Workbook:** [Copper_Price_Trend_Review_2022_2026.xlsx](Copper_Price_Trend_Review_2022_2026.xlsx)

![Copper price](charts/01_copper_price.png)

## Key findings

| Metric | Value |
|---|---|
| Change, Jan 2022 to Sep 2026 | **+48%** ($9,782 to $14,473 per tonne), 8.8% a year |
| Low / high | $7,545 (Jul 2022) / $14,473 (Sep 2026, a record) |
| Largest drawdown | −26% (Mar to Jul 2022) |
| Annualised volatility | 16.6% |
| Correlation with the US dollar (monthly returns) | −0.53 (a 1% dollar rise goes with about a 2% copper fall) |
| Copper-to-aluminium price ratio | 3.3 to 4.4 |

- **Macro (2022 to 2024):** Fed rate hikes (0.08% to 5.33%) and a strong dollar drove a 26% fall in 2022. Copper then traded in a range through 2023.
- **Supply (2025 to 2026):** the Grasberg and Kamoa-Kakula disruptions removed about 600 kt of expected 2026 mine supply (about 2.5% of the world total). World mine output fell 0.9% in Jan to Aug 2026.
- **Demand:** Chinese exchange stocks were very low and import premiums hit records in November 2026. Spot treatment charges went negative, which points to a shortage of concentrate.
- **Policy:** the threat of a US Section 232 tariff pulled stocks into the US. As tariff odds faded in November 2026, prices fell about 20% from the September peak.
- **Outlook:** prices are likely to stay high but volatile. Published 2027 forecasts range from about $12,900 to $15,400/t. ICSG forecasts a refined surplus of about 104 kt in 2026 and about 368 kt in 2027.

![Copper vs aluminium vs USD](charts/02_indexed_drivers.png)

## Repository contents

```
├── copper_analysis.py                        # analysis: stats, phases, charts, Excel workbook
├── data/
│   ├── monthly_raw.csv                       # copper, aluminium, USD index, fed funds (monthly)
│   ├── driver_timeline.csv                   # dated supply/demand/macro events with sources
│   └── summary_stats.json                    # output statistics
├── charts/                                   # PNG charts produced by the script
├── Copper_Price_Trend_Review_2022_2026.xlsx  # Data, Analysis, Drivers, Charts sheets (live formulas)
├── docs/Copper_Market_Review.pdf             # one-page market review
├── index.html                                # web version of the review (GitHub Pages)
└── requirements.txt
```

## How to run

```bash
pip install -r requirements.txt
python copper_analysis.py
```

The script reads `data/monthly_raw.csv`, prints summary statistics, and writes the charts to `charts/` and the Excel workbook to the project folder.

## Method

1. Downloaded monthly series from FRED (St. Louis Fed).
2. Calculated month-on-month and year-on-year changes, a 12-month moving average, the maximum drawdown and annualised volatility.
3. Split the period into six market phases at the price turning points.
4. Compared copper with its drivers: the correlation and beta of monthly log returns against the broad US dollar index, the correlation with the fed funds rate by sub-period, and performance against aluminium.
5. Built a timeline of supply, demand, policy and macro events through desktop research on industry reports.

**Limitations:** correlation does not show causation, the sample is short (57 months), and monthly averages hide intramonth swings. Market levels for October and November 2026 come from news reports, not from the monthly dataset.

## Data sources

| Series | Source | Code |
|---|---|---|
| Copper, USD/tonne | IMF Primary Commodity Prices via FRED | [PCOPPUSDM](https://fred.stlouisfed.org/series/PCOPPUSDM) |
| Aluminium, USD/tonne | IMF Primary Commodity Prices via FRED | [PALUMUSDM](https://fred.stlouisfed.org/series/PALUMUSDM) |
| Nominal Broad US Dollar Index | Federal Reserve via FRED | [DTWEXBGS](https://fred.stlouisfed.org/series/DTWEXBGS) |
| Effective Federal Funds Rate | Federal Reserve via FRED | [FEDFUNDS](https://fred.stlouisfed.org/series/FEDFUNDS) |

Market context:
- [Mining Weekly: ICSG forecast, 15 Oct 2026](https://www.miningweekly.com/article/icsg-sees-global-refined-copper-surplus-widening-in-2027-2026-10-15)
- [Copper Weekly Brief to 12 Nov 2026](https://copper.com.au/news/mining/copper-weekly-brief-to-12-november-2026/)
- [investingLive, 24 Nov 2026](https://investinglive.com/commodities/copper-sends-two-signals-a-20-slide-on-the-lme-record-premiums-in-china/)
- [ScrapMonster, 23 Sep 2026](https://www.scrapmonster.com/news/copper/copper-hits-all-time-high-2026-9-23/100077)
- [Mining.com, 2026 outlook](https://www.mining.com/coppers-tight-supply-and-tariff-risks-set-for-a-volatile-2026/)

Data retrieved 27 November 2026.
