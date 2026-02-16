#importing libraries
import pandas  as pd
import numpy as np
import matplotlib.pylab as plt
import seaborn as sns

plt.style.use('ggplot')

#part A

#importing datasets
 #dataset1- sentiment data (Fear & Greed Index)
sentiment=pd.read_csv(r'data/sentiment.csv',encoding='latin1')
 #dataset2-trade data(historical trade data)
trade=pd.read_csv(r'data/trade.csv',encoding='latin1')

#checking missing and number of rows and columns  and info about dataset
def dataset_overview(df, name):
    print(f"\n {name} Dataset Overview")
    print("-" * 20)
    print("Shape:", df.shape)
    print("\nMissing Values:\n", df.isna().sum())
    print("\nDuplicate Rows:", df.duplicated().sum())

dataset_overview(sentiment, "Sentiment")
dataset_overview(trade, "Trades")

#converting timestamps and aligining the dataset by date

sentiment['date'] = pd.to_datetime(sentiment['date']) #as this is the pattern for timestamp og - 1517463000

#for cleaner code and less confusion
sentiment = sentiment[['date', 'classification']]

sentiment = sentiment.rename(columns={'classification': 'sentiment'})


#trade  hv two differnt timestamps -one Timestamp IST and other is Timestamp(ts)
# Timestamp is  not clearly documneted

#coverting Timestamp IST into readable format

trade['timestamp'] = pd.to_datetime(
     trade['Timestamp IST'],
     format="%d-%m-%Y %H:%M",
     errors='coerce')

#as dataset is said to be aligned by dates
trade['date'] = pd.to_datetime(trade['timestamp'])

# #now lets merge both datasets on common column date
df = pd.merge(trade,sentiment,on='date',how='left')
print(df.columns)

# print(trade['date'].dtype)
# print(sentiment['date'].dtype)

#daily pnl per acc
daily_pnl = (
    df.groupby(['date', 'Account'])['Closed PnL']
      .sum()
      .reset_index()
)

#for win rate/acc
win_rate = (
    df.assign(win=df['Closed PnL'] > 0)
      .groupby('Account')['win']
      .mean()
      .reset_index(name='win_rate')
)

#for avg trade size/acc
avg_trade_size = (
    df.groupby('Account')['Size USD']
      .mean()
      .reset_index(name='avg_trade_size_usd')
)

#number of trades perday
trades_per_day = (
    df.groupby('date')
      .size()
      .reset_index(name='trades_count')
)


#for long and short ratio -we first need to Standardize buy as long and sell as short
df['position'] = df['Side'].map({
    'BUY': 'LONG',
    'SELL': 'SHORT'
})
#fro ratio
long_short_ratio = (
    df['position']
    .value_counts(normalize=True)
    .reset_index()
)

long_short_ratio.columns = ['position', 'ratio']

#for total profit loss per trader perday
daily_pnl = (
    df.groupby(['Account', 'date'])['Closed PnL']
      .sum()
      .reset_index()
      .rename(columns={'Closed PnL': 'daily_pnl'})
)

print(daily_pnl.head())

#account metrice
account_metrics = (
    daily_pnl.groupby('Account')['daily_pnl'].mean()
    .reset_index()
    .merge(win_rate, on='Account')
    .merge(avg_trade_size, on='Account')
)

print(account_metrics.head())

#part B-

#1.Does performance (PnL, win rate, drawdown proxy) differ between Fear vs Greed days?
#for simpification lets simplify sentiments into fear and greed
df['sentiment_group'] = df['sentiment'].astype(str).apply(
    lambda x: 'Fear' if 'Fear' in x else 'Greed'
)
   #for avg pnl
daily_pnl_sentiment = (
    df.groupby(['date', 'sentiment_group'])['Closed PnL']
      .sum()
      .reset_index()
)

avg_pnl_sentiment = (
    daily_pnl_sentiment.groupby('sentiment_group')['Closed PnL']
      .mean()
      .reset_index()
)

print(avg_pnl_sentiment)
   #plot 
sns.barplot(
    data=avg_pnl_sentiment,
    x='sentiment_group',
    y='Closed PnL'
)
plt.title('Average Daily PnL: Fear vs Greed')
plt.show()

#win rate
df['win'] = df['Closed PnL'] > 0

win_rate_sentiment = (
    df.groupby('sentiment_group')['win']
      .mean()
      .reset_index()
)

win_rate_sentiment['win_rate_percent'] = win_rate_sentiment['win'] * 100
print(win_rate_sentiment)

sns.barplot(
    data=win_rate_sentiment,
    x='sentiment_group',
    y='win_rate_percent'
)
plt.title('Win Rate: Fear vs Greed')
plt.show()

#drawdown proxy
pnl_volatility = (
    daily_pnl_sentiment.groupby('sentiment_group')['Closed PnL']
      .std()
      .reset_index()
)

print(pnl_volatility)
trade_freq = (
    df.groupby(['date', 'sentiment_group'])
      .size()
      .reset_index(name='trades_count')
)

avg_trade_freq = (
    trade_freq.groupby('sentiment_group')['trades_count']
      .mean()
      .reset_index()
)

print(avg_trade_freq)

#2.Do traders change behavior based on sentiment (trade frequency, leverage, long/short bias, position sizes)?

#trade ferq
trade_freq = (
    df.groupby(['date', 'sentiment_group'])
      .size()
      .reset_index(name='trades_count')
)

avg_trade_freq = (
    trade_freq.groupby('sentiment_group')['trades_count']
      .mean()
      .reset_index()
)

print(avg_trade_freq)

#longshort bias
long_short_sentiment = (
    df.groupby(['sentiment_group', 'Side'])
      .size()
      .reset_index(name='count')
)

long_short_sentiment['ratio'] = (
    long_short_sentiment
    .groupby('sentiment_group')['count']
    .transform(lambda x: x / x.sum())
)

print(long_short_sentiment)

#position sizes
position_size_sentiment = (
    df.groupby('sentiment_group')['Size USD']
      .mean()
      .reset_index()
)

print(position_size_sentiment)


#3.Identify 2–3 segments (examples):
  #high leverage vs low leverage traders
avg_position = (
    df.groupby('Account')['Size USD']
      .mean()
      .reset_index(name='avg_position_size')
)

threshold = avg_position['avg_position_size'].median()

avg_position['segment'] = avg_position['avg_position_size'].apply(
    lambda x: 'Large Position' if x >= threshold else 'Small Position'
)

print(avg_position.head())



  #frequent vs infrequent traders
trader_frequency = (
    df.groupby('Account')
      .size()
      .reset_index(name='trade_count')
)

threshold = trader_frequency['trade_count'].median()

trader_frequency['segment'] = trader_frequency['trade_count'].apply(
    lambda x: 'Frequent' if x >= threshold else 'Infrequent'
)

print(trader_frequency.head())





  #consistent winners vs inconsistent traders

trader_winrate = (
    df.groupby('Account')['win']
      .mean()
      .reset_index()
)

trader_winrate['segment'] = trader_winrate['win'].apply(
    lambda x: 'Consistent Winner' if x >= 0.6 else 'Inconsistent'
)

print(trader_winrate.head())
  



#4.Provide at least 3 insights backed by charts/tables.
 #avg daily pnl
daily_pnl_sentiment = (
    df.groupby(['date', 'sentiment_group'])['Closed PnL']
      .sum()
      .reset_index()
)

avg_daily_pnl = (
    daily_pnl_sentiment.groupby('sentiment_group')['Closed PnL']
      .mean()
      .reset_index()
)

print(avg_daily_pnl)
sns.barplot(
    data=avg_daily_pnl,
    x='sentiment_group',
    y='Closed PnL'
)
plt.title('Average Daily PnL by Market Sentiment')
plt.xlabel('Market Sentiment')
plt.ylabel('Average Daily PnL')
plt.show()


#Drawdown Proxy
pnl_volatility = (
    daily_pnl_sentiment.groupby('sentiment_group')['Closed PnL']
      .std()
      .reset_index(name='pnl_volatility')
)

print(pnl_volatility)

sns.barplot(
    data=pnl_volatility,
    x='sentiment_group',
    y='pnl_volatility'
)
plt.title('PnL Volatility (Risk) by Sentiment')
plt.xlabel('Market Sentiment')
plt.ylabel('PnL Volatility')
plt.show()

 #trade ferq
trade_frequency = (
    df.groupby(['date', 'sentiment_group'])
      .size()
      .reset_index(name='trades_count')
)

avg_trade_freq = (
    trade_frequency.groupby('sentiment_group')['trades_count']
      .mean()
      .reset_index()
)

print(avg_trade_freq)

sns.barplot(
    data=avg_trade_freq,
    x='sentiment_group',
    y='trades_count'
)
plt.title('Average Trade Frequency by Sentiment')
plt.xlabel('Market Sentiment')
plt.ylabel('Trades per Day')
plt.show()




#part C- in insights