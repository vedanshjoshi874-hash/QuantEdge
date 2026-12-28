# QuantEdge V2 | Portfolio construction, batch 2

**Retain B07 as the first-batch research comparator. No new rule justified a replacement.** The best development return was 15.12% for P02, below V1 by 3.69 percentage points, B07 by 5.79, Nifty by 19.03 and the basket by 36.63. P02 held the top two positive scores at monthly reviews without a core. It had a smaller drawdown than B07 (4.63% versus 6.08%) and paid about ₹1,975 less in development fees, but earned a lower Sharpe and invested only 19.14% on average. It lost money in both subsequent periods.

The [pre-run protocol](V2_PORTFOLIO_PROTOCOL.md) fixed 22 candidates and one development selection rule before coding. [Development scores](v2/portfolio/results/ranking.csv) and the [selection lock](v2/portfolio/results/lock.json) record the decision before this batch processed later years. Only P01–04 and P06 qualified. None satisfied the separate material improvement test. Both 2025 and 2026 were previously observed and are retrospective for V2. V1's original official evaluation and the first 30 V2 experiments were read from saved artifacts, never rerun.

## Annual and cumulative comparisons

Figures are net percentages. Construction shows core target / maximum satellite names / review / overlay. F means every ten trading sessions, M the first session each month. Base uses equal budgets within each sleeve. Inverse uses close divided by ATR within each sleeve. Regime scales exposure by the Nifty state. Both combines the two overlays. P01–04 are pure ranked portfolios.

Development compounds continuous 2022–24. Separate January resets precede 2025 and 2026, ending December 24, 2026. Linked multiplies the three independent wealth ratios. This hypothetical reinvestment resets halts and ignores differences in share rounding from carrying capital across windows. It is unsuitable as a continuous live track record.

|Rule|Construction|2022|2023|2024|Dev|2025|2026|Linked|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|V1|Frozen|-0.81|10.69|8.20|18.80|1.34|-3.54|16.14|
|B07|Rotation|2.00|8.81|8.93|20.90|0.51|-2.30|18.72|
|Nifty|Price index|2.72|20.03|8.80|34.15|10.05|-3.31|42.74|
|Basket|Equal hold|4.58|32.37|9.62|51.75|7.74|-0.17|63.20|
|P01|0% / 2 / F / base|3.19|3.62|2.36|9.46|0.70|-0.91|9.23|
|P02|0% / 2 / M / base|5.40|5.41|3.61|15.12|-1.96|-2.29|10.28|
|P03|0% / 3 / F / base|2.38|7.47|1.07|11.21|2.42|-3.65|9.74|
|P04|0% / 3 / M / base|4.23|6.64|3.27|14.79|0.50|-4.80|9.82|
|P05|40% / 2 / F / base|-8.15|0.00|0.00|-8.15|2.90|-1.06|-6.49|
|P06|40% / 2 / M / base|2.63|11.10|-0.93|12.96|1.68|0.37|15.29|
|P07|40% / 3 / F / base|-7.54|0.00|0.00|-7.54|3.97|-3.14|-6.89|
|P08|40% / 3 / M / base|-7.44|0.00|0.00|-7.44|3.29|-1.23|-5.57|
|P09|60% / 2 / F / base|-8.39|0.00|0.00|-8.39|3.93|0.10|-4.70|
|P10|60% / 2 / M / base|-7.50|0.00|0.00|-7.50|3.60|2.31|-1.96|
|P11|60% / 3 / F / base|-7.35|0.00|0.00|-7.35|4.68|-1.36|-4.33|
|P12|60% / 3 / M / base|-7.61|0.00|0.00|-7.61|4.71|1.38|-1.92|
|P13|80% / 2 / F / base|-7.31|0.00|0.00|-7.31|4.41|0.26|-2.98|
|P14|80% / 2 / M / base|-7.19|0.00|0.00|-7.19|5.38|4.09|1.80|
|P15|80% / 3 / F / base|-7.47|0.00|0.00|-7.47|4.96|0.13|-2.76|
|P16|80% / 3 / M / base|-7.40|0.00|0.00|-7.40|5.79|3.52|1.41|
|P17|60% / 3 / F / regime|-7.45|0.00|0.00|-7.45|4.85|-4.24|-7.08|
|P18|60% / 3 / M / regime|-7.23|0.00|0.00|-7.23|3.36|-2.34|-6.35|
|P19|60% / 3 / F / inverse|-7.19|0.00|0.00|-7.19|4.94|-1.05|-3.63|
|P20|60% / 3 / M / inverse|-7.47|0.00|0.00|-7.47|5.07|-0.24|-3.02|
|P21|60% / 3 / F / both|-7.24|0.00|0.00|-7.24|5.29|-4.20|-6.43|
|P22|60% / 3 / M / both|-7.17|0.00|0.00|-7.17|4.07|-3.75|-7.02|

## What constrained performance

- **The permanent halt dominated core portfolios.** Seventeen of 18 portfolios with a core crossed the 10% drawdown threshold in 2022. After liquidation they stayed in cash through 2024. Zero returns in those years reflect the rule. A drawdown is measured from a peak, so a halt can coexist with a smaller loss from initial capital. A gap or liquidation cost can take the loss beyond the trigger.
- **Core exposure could increase participation at a cost.** P06, the only surviving core portfolio, combined a 40% core with two monthly picks. It invested 31.28% versus P02's 19.14%, but turnover rose from 17.48× to 29.89×. It earned 12.96% with a 9.79% drawdown. Its fortnightly counterpart P05 hit the halt. The outcomes do not establish that more exposure alone improves returns.
- **Rebalancing mattered.** For pure ranked portfolios, moving from fortnightly to monthly raised development returns from 9.46% to 15.12% for two names and from 11.21% to 14.79% for three. Both monthly variants traded less and invested less. Stops can leave a monthly portfolio waiting in cash for weeks.
- **The overlays failed their matched comparison.** P11/P12 form the 60% core, three-name controls. P17/P18 scale by regime, P19/P20 allocate inversely to normalized volatility, P21/P22 do both. All eight halted. P22 came close to surviving at −10.03% maximum drawdown. Reclassifying that breach or adjusting the threshold after seeing it would bias the test.
- **Later resets change the picture.** P14 returned 4.09% in 2026 after losing 7.19% in development. P16 earned 5.79% in 2025 and 3.52% in 2026 after an early halt. Those gains cannot justify choosing either with hindsight. All linked candidate returns trail both V1 and B07.

## Period metrics

Return, daily peak-to-trough drawdown and invested share are percentages. Sharpe uses daily returns, 252 sessions and zero hurdle. Invested share averages daily closing market value divided by equity. Turn is two-sided traded notional divided by average equity, in multiples over the whole window. Fees are rupees at 0.20% per side on actual simulated notional, already deducted. Each window starts at ₹100,000. The last four columns are net return differences in percentage points. Halt days count sessions flagged by the permanent drawdown rule for new candidates. A dash indicates an inapplicable or unreported field.

### 2022–24 development

|Rule|Net|Max DD|Sharpe|Invested|Turn ×|Fees ₹|Halt days|Δ V1|Δ B07|Δ Nifty|Δ Basket|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|V1|18.80|-6.07|1.11|31.45|27.70|5,878.87|—|0.00|-2.10|-15.35|-32.94|
|B07|20.90|-6.08|1.31|28.19|26.76|5,761.97|—|2.10|0.00|-13.25|-30.84|
|Nifty|34.15|-16.47|0.78|100.00|—|0.00|—|15.35|13.25|0.00|-17.60|
|Basket|51.75|-15.23|1.08|94.01|1.96|475.48|—|32.94|30.84|17.60|0.00|
|P01|9.46|-4.39|0.70|23.37|25.45|5,330.21|0.00|-9.34|-11.44|-24.69|-42.28|
|P02|15.12|-4.63|1.15|19.14|17.48|3,786.52|0.00|-3.69|-5.79|-19.03|-36.63|
|P03|11.21|-6.58|0.64|32.53|34.16|7,255.81|0.00|-7.59|-9.69|-22.94|-40.54|
|P04|14.79|-5.54|0.95|25.67|23.96|5,162.23|0.00|-4.02|-6.12|-19.36|-36.96|
|P05|-8.15|-10.78|-0.90|5.10|8.54|1,583.37|627.00|-26.95|-29.05|-42.30|-59.90|
|P06|12.96|-9.79|0.78|31.28|29.89|6,411.82|0.00|-5.84|-7.94|-21.19|-38.78|
|P07|-7.54|-10.17|-0.78|5.29|8.43|1,570.38|632.00|-26.34|-28.44|-41.69|-59.28|
|P08|-7.44|-10.08|-1.00|3.85|6.53|1,218.25|630.00|-26.25|-28.35|-41.59|-59.19|
|P09|-8.39|-11.23|-0.85|5.23|9.08|1,677.31|648.00|-27.20|-29.29|-42.54|-60.14|
|P10|-7.50|-10.36|-0.97|3.83|6.37|1,187.08|656.00|-26.30|-28.40|-41.65|-59.25|
|P11|-7.35|-10.21|-0.72|5.36|8.28|1,543.68|656.00|-26.15|-28.25|-41.50|-59.09|
|P12|-7.61|-10.46|-0.96|3.95|6.69|1,244.36|657.00|-26.41|-28.51|-41.76|-59.36|
|P13|-7.31|-10.50|-0.99|2.72|6.12|1,138.12|697.00|-26.11|-28.21|-41.46|-59.06|
|P14|-7.19|-10.86|-0.80|4.45|7.65|1,427.90|658.00|-25.99|-28.09|-41.34|-58.93|
|P15|-7.47|-10.65|-1.00|2.78|6.22|1,154.90|697.00|-26.27|-28.37|-41.62|-59.21|
|P16|-7.40|-11.07|-0.81|4.52|7.82|1,456.21|658.00|-26.21|-28.30|-41.55|-59.15|
|P17|-7.45|-10.31|-0.84|4.41|8.00|1,491.29|647.00|-26.25|-28.35|-41.60|-59.20|
|P18|-7.23|-10.09|-1.03|3.42|5.94|1,109.11|655.00|-26.03|-28.13|-41.38|-58.98|
|P19|-7.19|-10.06|-0.71|5.26|8.14|1,520.58|655.00|-26.00|-28.09|-41.34|-58.94|
|P20|-7.47|-10.33|-0.94|3.94|6.63|1,235.35|656.00|-26.27|-28.37|-41.62|-59.22|
|P21|-7.24|-10.10|-0.81|4.37|8.04|1,501.87|647.00|-26.04|-28.14|-41.39|-58.98|
|P22|-7.17|-10.03|-1.02|3.52|6.21|1,161.39|632.00|-25.97|-28.07|-41.32|-58.91|

### 2025 diagnostic

|Rule|Net|Max DD|Sharpe|Invested|Turn ×|Fees ₹|Halt days|Δ V1|Δ B07|Δ Nifty|Δ Basket|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|V1|1.34|-3.06|0.34|28.45|8.84|1,756.89|—|0.00|0.83|-8.71|-6.39|
|B07|0.51|-2.78|0.14|27.50|9.22|1,828.46|—|-0.83|0.00|-9.54|-7.23|
|Nifty|10.05|-8.71|0.88|100.00|—|0.00|—|8.71|9.54|0.00|2.32|
|Basket|7.74|-11.80|0.68|91.85|1.94|385.25|—|6.39|7.23|-2.32|0.00|
|P01|0.70|-2.93|0.19|24.06|9.70|1,921.85|0.00|-0.64|0.19|-9.35|-7.03|
|P02|-1.96|-5.97|-0.61|16.06|6.29|1,216.25|0.00|-3.30|-2.46|-12.01|-9.69|
|P03|2.42|-4.33|0.48|34.96|11.53|2,283.60|0.00|1.08|1.91|-7.63|-5.31|
|P04|0.50|-5.70|0.14|23.75|7.40|1,445.41|0.00|-0.84|-0.01|-9.55|-7.24|
|P05|2.90|-4.36|0.53|39.48|14.30|2,841.38|0.00|1.56|2.40|-7.15|-4.83|
|P06|1.68|-4.87|0.40|29.80|9.58|1,881.97|0.00|0.34|1.17|-8.37|-6.05|
|P07|3.97|-5.00|0.64|46.43|15.41|3,060.79|0.00|2.63|3.46|-6.08|-3.77|
|P08|3.29|-4.68|0.65|34.50|10.29|2,034.43|0.00|1.95|2.78|-6.76|-4.45|
|P09|3.93|-5.54|0.60|48.85|16.86|3,348.04|0.00|2.59|3.42|-6.12|-3.81|
|P10|3.60|-4.61|0.65|37.58|11.47|2,269.68|0.00|2.26|3.09|-6.45|-4.14|
|P11|4.68|-5.96|0.66|53.20|17.55|3,486.54|0.00|3.34|4.17|-5.37|-3.06|
|P12|4.71|-4.40|0.78|40.88|11.99|2,384.09|0.00|3.37|4.20|-5.34|-3.03|
|P13|4.41|-6.63|0.57|58.40|19.71|3,907.61|0.00|3.06|3.90|-5.65|-3.33|
|P14|5.38|-5.10|0.79|45.50|13.40|2,670.20|0.00|4.04|4.88|-4.67|-2.35|
|P15|4.96|-6.82|0.62|60.74|20.11|3,992.12|0.00|3.61|4.45|-5.10|-2.78|
|P16|5.79|-5.10|0.82|47.10|13.72|2,738.66|0.00|4.45|5.29|-4.26|-1.94|
|P17|4.85|-3.82|0.85|44.64|15.02|2,989.15|0.00|3.51|4.34|-5.20|-2.88|
|P18|3.36|-5.40|0.75|32.65|9.86|1,941.56|0.00|2.02|2.85|-6.69|-4.37|
|P19|4.94|-5.89|0.70|53.01|17.72|3,528.46|0.00|3.60|4.43|-5.11|-2.80|
|P20|5.07|-4.37|0.84|40.89|11.96|2,383.20|0.00|3.73|4.56|-4.98|-2.67|
|P21|5.29|-3.69|0.92|44.31|14.93|2,981.27|0.00|3.94|4.78|-4.76|-2.45|
|P22|4.07|-4.87|0.89|32.92|9.61|1,900.10|0.00|2.73|3.56|-5.98|-3.67|

### 2026 retrospective

|Rule|Net|Max DD|Sharpe|Invested|Turn ×|Fees ₹|Halt days|Δ V1|Δ B07|Δ Nifty|Δ Basket|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|V1|-3.54|-4.52|-0.93|17.26|8.67|1,706.16|—|0.00|-1.24|-0.22|-3.36|
|B07|-2.30|-4.24|-0.72|11.99|5.83|1,159.52|—|1.24|0.00|1.01|-2.13|
|Nifty|-3.31|-15.56|-0.16|100.00|—|0.00|—|0.22|-1.01|0.00|-3.14|
|Basket|-0.17|-12.08|0.06|88.45|1.88|357.95|—|3.36|2.13|3.14|0.00|
|P01|-0.91|-5.32|-0.21|18.32|7.38|1,489.10|0.00|2.63|1.39|2.41|-0.73|
|P02|-2.29|-3.66|-0.67|16.25|6.12|1,213.05|0.00|1.24|0.01|1.02|-2.12|
|P03|-3.65|-6.19|-0.80|22.81|10.17|2,022.51|0.00|-0.12|-1.36|-0.34|-3.48|
|P04|-4.80|-6.43|-1.30|17.98|7.88|1,540.40|0.00|-1.27|-2.50|-1.49|-4.63|
|P05|-1.06|-5.63|-0.16|32.93|13.29|2,612.48|0.00|2.47|1.24|2.25|-0.89|
|P06|0.37|-3.60|0.10|26.30|10.30|2,059.46|0.00|3.91|2.67|3.68|0.54|
|P07|-3.14|-7.49|-0.51|35.63|14.92|2,903.77|0.00|0.40|-0.84|0.17|-2.97|
|P08|-1.23|-4.45|-0.22|27.30|11.40|2,261.02|0.00|2.31|1.07|2.09|-1.05|
|P09|0.10|-7.26|0.05|42.63|16.63|3,244.96|0.00|3.64|2.40|3.41|0.27|
|P10|2.31|-4.56|0.40|32.83|12.45|2,506.82|0.00|5.84|4.61|5.62|2.48|
|P11|-1.36|-8.04|-0.15|43.83|18.13|3,514.03|0.00|2.18|0.94|1.96|-1.18|
|P12|1.38|-4.86|0.25|33.87|13.32|2,669.23|0.00|4.92|3.68|4.70|1.56|
|P13|0.26|-8.67|0.08|51.01|20.31|3,932.27|0.00|3.79|2.56|3.57|0.43|
|P14|4.09|-5.47|0.56|39.73|14.82|2,996.86|0.00|7.62|6.38|7.40|4.26|
|P15|0.13|-8.78|0.06|51.68|20.87|4,032.66|0.00|3.66|2.43|3.44|0.30|
|P16|3.52|-5.68|0.49|40.34|15.30|3,084.34|0.00|7.06|5.82|6.83|3.70|
|P17|-4.24|-7.65|-0.83|28.86|13.25|2,558.48|0.00|-0.70|-1.94|-0.93|-4.07|
|P18|-2.34|-5.06|-0.56|21.96|9.51|1,874.71|0.00|1.20|-0.04|0.97|-2.17|
|P19|-1.05|-7.93|-0.11|43.09|17.46|3,401.01|0.00|2.49|1.25|2.27|-0.87|
|P20|-0.24|-4.76|-0.01|33.39|13.27|2,642.19|0.00|3.29|2.06|3.07|-0.07|
|P21|-4.20|-7.38|-0.85|27.62|13.02|2,524.74|0.00|-0.66|-1.90|-0.88|-4.02|
|P22|-3.75|-6.04|-0.95|20.78|9.49|1,854.44|0.00|-0.22|-1.45|-0.44|-3.58|

## Construction, accounting and limitations

Use the existing TCS, RELIANCE, LT, TITAN and SUNPHARMA universe with 2021 warm-up. The only stock scores are trend 10%, momentum 20%, volume confirmation 20%, volatility 20% and Relative Market Resilience 30%. The core includes all names. A strictly positive composite is required for satellite membership. The highest eligible names share the residual sleeve. If none qualify the sleeve waits in cash. Inverse sizing uses reciprocal ATR14 as a fraction of close. The V2 Nifty trend and volatility overlay sets 100%, 75% or 40% exposure in bull, sideways or bear conditions before caps.

Overlapping sleeve weights are combined before the 20% stock cap. Excess stays in cash. Two or three standalone holdings can target at most 40% or 60%. For example, with three eligible picks P11 targets 12% core per name plus 13.33% per pick. The cap reduces the combined portfolio to 84% before integer sizing and risk constraints. A core designation does not immunize positions from stops. Changes in market value can move weights between reviews.

Orders use review-close information and next opens, reducing positions before additions. Sizing uses whole shares, available cash, a 1% per-name planned risk budget including fees and a two-ATR trailing stop. Stop gaps fill at the open. A 5% monthly pause resets monthly. The 10% drawdown halt persists through the window. No leverage or cash yield. Prior holders receive ex-date dividends. Final-close liquidation includes fees. Last-open target trades are skipped. Daily bars cannot establish intraday execution quality, slippage or precise sequencing.

V1 and B07 comparisons use saved daily equity, cash and fills. The first-close equal-budget basket retains dividends in cash and pays entry and exit costs. The frictionless Nifty price index is a fully exposed reference without modeled trades or dividends. These benchmarks do not face the portfolio risk stops. Fixed stocks, correlated trials, known later results and the unresolved July 2023 Reliance/Jio Financial Services entitlement limit interpretation. No fabricated entitlement or retrospective parameter changes were used.

## Evidence

[Grid](v2/portfolio/results/grid.csv) · [Development](v2/portfolio/results/development.csv) · [2025](v2/portfolio/results/validation.csv) · [2026](v2/portfolio/results/retrospective.csv) · [Simulator](v2/portfolio/batch.py) · [Tests](v2/portfolio/test_batch.py)

The CSVs retain unrounded ratios, trough dates and monthly pause counts. Regenerate only this report with `.venv/bin/python -m v2.portfolio.report`. The batch runner requires authorized private data and refuses to overwrite the existing results directory.
