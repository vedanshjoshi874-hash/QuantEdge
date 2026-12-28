"""Render only the saved aggregate results. No price data or simulations."""
from pathlib import Path
import json
import pandas as pd

RESULT = Path(__file__).parent/'results'


def table(frame):
    def fmt(x):
        if isinstance(x, str):
            return x
        return '—' if pd.isna(x) else f'{x:,.2f}'
    rows = ['|Rule|'+'|'.join(frame.columns)+'|', '|---|'+'---:|'*len(frame.columns)]
    for name, values in frame.iterrows():
        rows.append('|'+name+'|'+'|'.join(map(fmt, values))+'|')
    return '\n'.join(rows)


def render():
    def read(name):
        return pd.read_csv(RESULT/(name+'.csv'), index_col='id')
    d, v, r = map(read, ['development','validation','retrospective'])
    rules = read('grid')
    assert json.loads((RESULT/'lock.json').read_text())['selected']=='P02'
    assert sum(d.halt_days>0)==17
    annual = d[['2022','2023','2024']].copy()
    annual['Dev'] = d.net
    annual['2025'] = v.net
    annual['2026'] = r.net
    annual['Linked'] = (1+d.net)*(1+v.net)*(1+r.net)-1
    annual *= 100
    annual.insert(0,'Construction',[
        'Frozen','Rotation','Price index','Equal hold',
        *[f'{int(x.core*100)}% / {x["count"]} / {x.schedule} / {x["mode"]}'
          for _, x in rules.iterrows()]])
    parts = ["""# QuantEdge V2 | Portfolio construction, batch 2

**Retain B07 as the first-batch research comparator. No new rule justified a replacement.** The best development return was 15.12% for P02, below V1 by 3.69 percentage points, B07 by 5.79, Nifty by 19.03 and the basket by 36.63. P02 held the top two positive scores at monthly reviews without a core. It had a smaller drawdown than B07 (4.63% versus 6.08%) and paid about ₹1,975 less in development fees, but earned a lower Sharpe and invested only 19.14% on average. It lost money in both subsequent periods.

The [pre-run protocol](V2_PORTFOLIO_PROTOCOL.md) fixed 22 candidates and one development selection rule before coding. [Development scores](v2/portfolio/results/ranking.csv) and the [selection lock](v2/portfolio/results/lock.json) record the decision before this batch processed later years. Only P01–04 and P06 qualified. None satisfied the separate material improvement test. Both 2025 and 2026 were previously observed and are retrospective for V2. V1's original official evaluation and the first 30 V2 experiments were read from saved artifacts, never rerun.

## Annual and cumulative comparisons

Figures are net percentages. Construction shows core target / maximum satellite names / review / overlay. F means every ten trading sessions, M the first session each month. Base uses equal budgets within each sleeve. Inverse uses close divided by ATR within each sleeve. Regime scales exposure by the Nifty state. Both combines the two overlays. P01–04 are pure ranked portfolios.

Development compounds continuous 2022–24. Separate January resets precede 2025 and 2026, ending December 24, 2026. Linked multiplies the three independent wealth ratios. This hypothetical reinvestment resets halts and ignores differences in share rounding from carrying capital across windows. It is unsuitable as a continuous live track record.""",table(annual),
"""## What constrained performance

- **The permanent halt dominated core portfolios.** Seventeen of 18 portfolios with a core crossed the 10% drawdown threshold in 2022. After liquidation they stayed in cash through 2024. Zero returns in those years reflect the rule. A drawdown is measured from a peak, so a halt can coexist with a smaller loss from initial capital. A gap or liquidation cost can take the loss beyond the trigger.
- **Core exposure could increase participation at a cost.** P06, the only surviving core portfolio, combined a 40% core with two monthly picks. It invested 31.28% versus P02's 19.14%, but turnover rose from 17.48× to 29.89×. It earned 12.96% with a 9.79% drawdown. Its fortnightly counterpart P05 hit the halt. The outcomes do not establish that more exposure alone improves returns.
- **Rebalancing mattered.** For pure ranked portfolios, moving from fortnightly to monthly raised development returns from 9.46% to 15.12% for two names and from 11.21% to 14.79% for three. Both monthly variants traded less and invested less. Stops can leave a monthly portfolio waiting in cash for weeks.
- **The overlays failed their matched comparison.** P11/P12 form the 60% core, three-name controls. P17/P18 scale by regime, P19/P20 allocate inversely to normalized volatility, P21/P22 do both. All eight halted. P22 came close to surviving at −10.03% maximum drawdown. Reclassifying that breach or adjusting the threshold after seeing it would bias the test.
- **Later resets change the picture.** P14 returned 4.09% in 2026 after losing 7.19% in development. P16 earned 5.79% in 2025 and 3.52% in 2026 after an early halt. Those gains cannot justify choosing either with hindsight. All linked candidate returns trail both V1 and B07.

## Period metrics

Return, daily peak-to-trough drawdown and invested share are percentages. Sharpe uses daily returns, 252 sessions and zero hurdle. Invested share averages daily closing market value divided by equity. Turn is two-sided traded notional divided by average equity, in multiples over the whole window. Fees are rupees at 0.20% per side on actual simulated notional, already deducted. Each window starts at ₹100,000. The last four columns are net return differences in percentage points. Halt days count sessions flagged by the permanent drawdown rule for new candidates. A dash indicates an inapplicable or unreported field."""]
    for title, frame in [('2022–24 development',d),('2025 diagnostic',v),('2026 retrospective',r)]:
        stats = frame[['net','dd','sharpe','invested','turnover','fees','halt_days',
                       'vs_V1','vs_B07','vs_Nifty','vs_Basket']].copy()
        for col in ['net','dd','invested','vs_V1','vs_B07','vs_Nifty','vs_Basket']:
            stats[col] *= 100
        stats.columns = ['Net','Max DD','Sharpe','Invested','Turn ×','Fees ₹','Halt days',
                         'Δ V1','Δ B07','Δ Nifty','Δ Basket']
        parts.extend(['### '+title,table(stats)])
    parts.append("""## Construction, accounting and limitations

Use the existing TCS, RELIANCE, LT, TITAN and SUNPHARMA universe with 2021 warm-up. The only stock scores are trend 10%, momentum 20%, volume confirmation 20%, volatility 20% and Relative Market Resilience 30%. The core includes all names. A strictly positive composite is required for satellite membership. The highest eligible names share the residual sleeve. If none qualify the sleeve waits in cash. Inverse sizing uses reciprocal ATR14 as a fraction of close. The V2 Nifty trend and volatility overlay sets 100%, 75% or 40% exposure in bull, sideways or bear conditions before caps.

Overlapping sleeve weights are combined before the 20% stock cap. Excess stays in cash. Two or three standalone holdings can target at most 40% or 60%. For example, with three eligible picks P11 targets 12% core per name plus 13.33% per pick. The cap reduces the combined portfolio to 84% before integer sizing and risk constraints. A core designation does not immunize positions from stops. Changes in market value can move weights between reviews.

Orders use review-close information and next opens, reducing positions before additions. Sizing uses whole shares, available cash, a 1% per-name planned risk budget including fees and a two-ATR trailing stop. Stop gaps fill at the open. A 5% monthly pause resets monthly. The 10% drawdown halt persists through the window. No leverage or cash yield. Prior holders receive ex-date dividends. Final-close liquidation includes fees. Last-open target trades are skipped. Daily bars cannot establish intraday execution quality, slippage or precise sequencing.

V1 and B07 comparisons use saved daily equity, cash and fills. The first-close equal-budget basket retains dividends in cash and pays entry and exit costs. The frictionless Nifty price index is a fully exposed reference without modeled trades or dividends. These benchmarks do not face the portfolio risk stops. Fixed stocks, correlated trials, known later results and the unresolved July 2023 Reliance/Jio Financial Services entitlement limit interpretation. No fabricated entitlement or retrospective parameter changes were used.

## Evidence

[Grid](v2/portfolio/results/grid.csv) · [Development](v2/portfolio/results/development.csv) · [2025](v2/portfolio/results/validation.csv) · [2026](v2/portfolio/results/retrospective.csv) · [Simulator](v2/portfolio/batch.py) · [Tests](v2/portfolio/test_batch.py)

The CSVs retain unrounded ratios, trough dates and monthly pause counts. Regenerate only this report with `.venv/bin/python -m v2.portfolio.report`. The batch runner requires authorized private data and refuses to overwrite the existing results directory.""")
    return '\n\n'.join(parts)+'\n'


if __name__ == '__main__':
    Path('V2_PORTFOLIO_RESEARCH.md').write_text(render())
