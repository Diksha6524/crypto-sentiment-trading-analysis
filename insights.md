Insight 1: Performance differs by market sentiment

Average daily PnL and win rate are higher during Greed days.

Fear days show lower returns and higher PnL volatility (drawdown proxy).

Evidence:avg_daily_pnl_fearvrgreed.png

Insight 2: Risk increases during Fear periods

PnL volatility is significantly higher on Fear days.

High-leverage traders are disproportionately affected by losses during Fear sentiment.
Evidence: pnl_volatilty_by_sentiments.png

Insight 3: Traders change behavior based on sentiment

Trade frequency and position sizes decrease during Fear days.

Long bias increases during Greed days, while Fear days show more balanced or reduced exposure.

Evidence: avg_trade_ferq_by_sentiments.png



Key Metrics-
key metrics were computed to evaluate trader performance and behavior under different market sentiment

Daily PnL per Account
Total profit or loss aggregated per account on a daily basis using Closed PnL.

Win Rate
Percentage of profitable trades per account, where a trade is considered a win if Closed PnL > 0.

Average Trade Size (USD)
Mean trade size per account calculated using Size USD, serving as a proxy for position sizing / leverage behavior.

Trade Frequency
Number of trades executed per day, used to assess behavioral changes under Fear vs Greed sentiment.

Long / Short Ratio
Distribution of BUY (Long) vs SELL (Short) trades to identify directional bias.

PnL Volatility (Drawdown Proxy)
Standard deviation of daily PnL, used as a proxy for risk and drawdowns under different sentiment regimes.

Trader Segments

Large vs Small Position traders (based on median position size)

Frequent vs Infrequent traders (based on median trade count)

Consistent vs Inconsistent traders (based on win rate threshold)