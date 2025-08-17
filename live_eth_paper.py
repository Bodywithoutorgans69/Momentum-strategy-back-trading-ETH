import backtrader as bt
import yfinance as yf
import pandas as pd

# Replace PrintCloseStrategy with this MomentumStrategy
class MomentumStrategy(bt.Strategy):
    params = (
        ('momentum_period', 5),
    )
    
    def __init__(self):
        # Calculate momentum: difference between close and close n bars ago
        self.momentum = self.datas[0].close - self.datas[0].close(-self.params.momentum_period)
    
    def next(self):
        if not self.position:  # Not in the market
            if self.momentum[0] > 0:  # Positive momentum -> buy
                self.buy()
                print(f"BUY at {self.datas[0].close[0]}")
        else:  # In the market
            if self.momentum[0] <= 0:  # Momentum dropped -> sell
                self.sell()
                print(f"SELL at {self.datas[0].close[0]}")

def run_live():
    # Download data
    df = yf.download("ETH-USD", period="1d", interval="1m")

    # Reset index so datetime is a column
    df.reset_index(inplace=True)

    # Flatten MultiIndex columns if any
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = ['_'.join(filter(None, map(str, col))).lower() for col in df.columns.values]
    else:
        df.columns = [col.lower() for col in df.columns]

    # Rename 'datetime_' to 'datetime' for Backtrader
    if 'datetime_' in df.columns:
        df.rename(columns={'datetime_': 'datetime'}, inplace=True)

    print(type(df))
    print(df.head())

    cerebro = bt.Cerebro()

    # Create Backtrader data feed
    data = bt.feeds.PandasData(
        dataname=df,
        datetime='datetime',
        open='open_eth-usd',
        high='high_eth-usd',
        low='low_eth-usd',
        close='close_eth-usd',
        volume='volume_eth-usd',
        openinterest=-1  # No open interest column
    )

    cerebro.adddata(data)

    # Add the MomentumStrategy instead of PrintCloseStrategy
    cerebro.addstrategy(MomentumStrategy)
    cerebro.run()

if __name__ == "__main__":
    run_live()
