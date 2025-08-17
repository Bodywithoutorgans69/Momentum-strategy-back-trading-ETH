import backtrader as bt
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta

# --- Backend Strategy ---
class MomentumStrategy(bt.Strategy):
    params = (
        ('momentum_period', 5),
    )
    
    def __init__(self):
        # Momentum = close - close n bars ago
        self.momentum = self.datas[0].close - self.datas[0].close(-self.params.momentum_period)
        self.trades = []  # Store trades for frontend visualization
    
    def next(self):
        if not self.position:  # Not in the market
            if self.momentum[0] > 0:  # Positive momentum -> buy
                self.buy()
                self.trades.append(('BUY', self.datas[0].datetime.datetime(0), self.datas[0].close[0]))
        else:  # Already in the market
            if self.momentum[0] <= 0:  # Momentum dropped -> sell
                self.sell()
                self.trades.append(('SELL', self.datas[0].datetime.datetime(0), self.datas[0].close[0]))

# --- Backend Data Fetch ---
def fetch_last_12h(symbol="ETH-USD"):
    now = datetime.utcnow()
    start_time = now - timedelta(hours=12)

    df = yf.download(
        symbol,
        start=start_time,
        end=now,
        interval="1m"
    )

    if df.empty:
        raise ValueError("No data fetched. Check symbol or internet connection.")

    df.reset_index(inplace=True)
    df.columns = [col.lower() for col in df.columns]
    if 'datetime' not in df.columns:
        df.rename(columns={'index': 'datetime'}, inplace=True)

    return df

# --- Run strategy ---
def run_live():
    df = fetch_last_12h()
    
    cerebro = bt.Cerebro()
    data = bt.feeds.PandasData(
        dataname=df,
        datetime='datetime',
        open='open',
        high='high',
        low='low',
        close='close',
        volume='volume',
        openinterest=-1
    )
    cerebro.adddata(data)
    cerebro.addstrategy(MomentumStrategy)
    
    strategies = cerebro.run()
    return strategies[0], df  # Return strategy instance and dataframe for frontend use

# --- Example of usage with frontend ---
if __name__ == "__main__":
    strat, df = run_live()
    print("Trades executed:")
    for trade in strat.trades:
        print(trade)
