import yfinance as yf
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
from datetime import datetime, timedelta

# --------------------
# 1️⃣ Download data
# --------------------
end_time = datetime.now()
start_time = end_time - timedelta(days=5)

df = yf.download("ETH-USD", start=start_time, end=end_time, interval="1m")

# Flatten multi-index if needed
if isinstance(df.columns, pd.MultiIndex):
    df.columns = [col[1] if col[0] == 'Adj Close' else col[0] for col in df.columns]

df.dropna(inplace=True)
df.rename(columns={
    'Open': 'open',
    'High': 'high',
    'Low': 'low',
    'Close': 'close',
    'Adj Close': 'close',
    'Volume': 'volume'
}, inplace=True)

# Resample to 15-min
df = df.resample('15min').agg({
    'open': 'first',
    'high': 'max',
    'low': 'min',
    'close': 'last',
    'volume': 'sum'
}).dropna()

# --------------------
# 2️⃣ Indicators
# --------------------
df['ma20'] = df['close'].rolling(20).mean()
df['ma50'] = df['close'].rolling(50).mean()
df['momentum'] = df['close'].diff(20)
df['roc'] = df['close'].pct_change(20) * 100
df['signal'] = 0
df.loc[df['momentum'] > 0, 'signal'] = 1
df.loc[df['momentum'] < 0, 'signal'] = -1

# --------------------
# 3️⃣ Interactive 3-Panel Chart
# --------------------
fig = go.Figure()

# 3.1 Candlestick + MA + Buy/Sell signals
fig.add_trace(go.Candlestick(
    x=df.index,
    open=df['open'],
    high=df['high'],
    low=df['low'],
    close=df['close'],
    name='Candlestick'
))
fig.add_trace(go.Scatter(x=df.index, y=df['ma20'], mode='lines', name='MA20', line=dict(color='blue', dash='dash')))
fig.add_trace(go.Scatter(x=df.index, y=df['ma50'], mode='lines', name='MA50', line=dict(color='orange', dash='dash')))
fig.add_trace(go.Scatter(
    x=df.index[df['signal'] == 1],
    y=df['close'][df['signal'] == 1],
    mode='markers',
    marker=dict(symbol='triangle-up', color='green', size=12),
    name='Buy'
))
fig.add_trace(go.Scatter(
    x=df.index[df['signal'] == -1],
    y=df['close'][df['signal'] == -1],
    mode='markers',
    marker=dict(symbol='triangle-down', color='red', size=12),
    name='Sell'
))

# 3.2 Volume bars (secondary panel)
fig.add_trace(go.Bar(
    x=df.index,
    y=df['volume'],
    name='Volume',
    marker_color='purple',
    yaxis='y2',
    opacity=0.4
))

# 3.3 Momentum & ROC panel (third panel)
fig.add_trace(go.Scatter(
    x=df.index,
    y=df['momentum'],
    mode='lines',
    name='Momentum',
    yaxis='y3',
    line=dict(color='cyan')
))
fig.add_trace(go.Scatter(
    x=df.index,
    y=df['roc'],
    mode='lines',
    name='ROC (%)',
    yaxis='y3',
    line=dict(color='magenta')
))

# --------------------
# Layout & subplots
# --------------------
fig.update_layout(
    title='ETH-USD Advanced Interactive Chart',
    template='plotly_dark',
    xaxis=dict(domain=[0, 1], title='Time'),
    yaxis=dict(title='Price ($)', domain=[0.55, 1]),
    yaxis2=dict(title='Volume', domain=[0.35, 0.55], showgrid=False),
    yaxis3=dict(title='Momentum / ROC', domain=[0, 0.35], showgrid=False),
    height=800,
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
)
fig.update_xaxes(rangeslider_visible=False)

# --------------------
# 4️⃣ Force open in browser
# --------------------
pio.renderers.default = "browser"
fig.show()
