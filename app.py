import requests
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
from textblob import TextBlob
from datetime import datetime
import numpy as np
from sklearn.linear_model import LinearRegression

# -------------------------------
# 🔐 WALLET SETTINGS (INR)
# -------------------------------
BUY_PRICE_ZONE = 7500000    # ₹75 lakh
SELL_PRICE_ZONE = 9000000   # ₹90 lakh

INR_BALANCE = 500000        # Virtual Cash: ₹5 lakh
BTC_BALANCE = 0
TRADE_AMOUNT = 100000       # Amount per trade: ₹1 lakh
last_action = None

# -------------------------------
# 1. Historical & Live Price Fetch
# -------------------------------
def get_bitcoin_data():
    try:
        url_live = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd,inr"
        live_data = requests.get(url_live).json()
        usd = live_data['bitcoin']['usd']
        inr = live_data['bitcoin']['inr']

        url_hist = "https://api.coingecko.com/api/v3/coins/bitcoin/market_chart?vs_currency=usd&days=7&interval=daily"
        hist_data = requests.get(url_hist).json()
        prices = [p[1] for p in hist_data['prices']]

        return usd, inr, prices
    except Exception as e:
        print(f"Error fetching data: {e}")
        return None, None, None

# -------------------------------
# 2. News Sentiment Analysis
# -------------------------------
def get_news_sentiment():
    try:
        url = "https://newsapi.org/v2/everything?q=bitcoin&apiKey=7d11b8c30e074124a6343779e81d5aa7"
        response = requests.get(url).json()
        sentiments = []
        articles = response.get("articles", [])[:15]

        for article in articles:
            if article['title']:
                blob = TextBlob(article['title'])
                sentiments.append(blob.sentiment.polarity)
        return sentiments
    except:
        return []

# -------------------------------
# 🪙 AUTOMATED PROTOTYPE WALLET LOGIC
# -------------------------------
def wallet_trade(price_inr, avg_sentiment):
    global INR_BALANCE, BTC_BALANCE, last_action

    print("\n🤖 PROTOTYPE TRADING BOT STATUS:")
    print(f"💼 Current Wallet → Cash: ₹{INR_BALANCE:,.0f} | BTC: {BTC_BALANCE:.6f}")

    if price_inr <= BUY_PRICE_ZONE and INR_BALANCE >= TRADE_AMOUNT and avg_sentiment > 0.05:
        btc_bought = TRADE_AMOUNT / price_inr
        BTC_BALANCE += btc_bought
        INR_BALANCE -= TRADE_AMOUNT
        last_action = "BUY"
        print(f"STATUS: ✅ BUY EXECUTED (Price ₹{price_inr:,.0f} in Value Zone + Positive Sentiment)")
    elif price_inr >= SELL_PRICE_ZONE and BTC_BALANCE > 0:
        inr_gained = BTC_BALANCE * price_inr
        INR_BALANCE += inr_gained
        print(f"STATUS: 💰 SELL EXECUTED (Target ₹{price_inr:,.0f} reached)")
        BTC_BALANCE = 0
        last_action = "SELL"
    else:
        print("STATUS: ⏳ MONITORING (Holding positions)")

# -------------------------------
# 3. ANIMATED ML Prediction Graph
# -------------------------------
def plot_animated_graph(price_history, current_price_usd):
    all_prices = price_history + [current_price_usd]
    days = list(range(len(all_prices)))
    
    # ML Prediction
    model = LinearRegression()
    model.fit(np.array(days).reshape(-1, 1), all_prices)
    predicted_price = model.predict(np.array([[len(all_prices)]]))[0]
    
    # Plot Setup (Dark Theme)
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.set_facecolor('#121212') 
    fig.patch.set_facecolor('#121212')
    
    line, = ax.plot([], [], marker='o', color='#00ff00', label="Live Trend (USD)", linewidth=2)
    forecast_line, = ax.plot([], [], 'r--', marker='x', label="AI Forecast", linewidth=2)
    
    ax.set_xlim(0, len(all_prices) + 1)
    ax.set_ylim(min(all_prices) - 2000, max(all_prices) + 3000)
    ax.set_title("Bitcoin Real-Time AI Forecasting", color='white', fontsize=14)
    ax.tick_params(colors='white')
    ax.grid(color='gray', linestyle='--', alpha=0.3)
    ax.legend()

    def update(frame):
        line.set_data(days[:frame], all_prices[:frame])
        if frame == len(all_prices):
            forecast_line.set_data([len(all_prices)-1, len(all_prices)], [current_price_usd, predicted_price])
        return line, forecast_line

    ani = FuncAnimation(fig, update, frames=len(all_prices) + 1, interval=300, repeat=False)
    plt.show()
    return predicted_price

# -------------------------------
# MAIN FUNCTION
# -------------------------------
def main():
    print("-" * 50)
    print("🔮 BITCOIN AI ADVISOR + SMART WALLET (ANIMATED)")
    print("-" * 50)

    usd, inr, price_history = get_bitcoin_data()
    sentiments = get_news_sentiment()

    if usd and price_history:
        avg_sentiment = sum(sentiments) / len(sentiments) if sentiments else 0
        print(f"💰 Market Price: ${usd:,} | ₹{inr:,}")
        print(f"📊 Global News Sentiment: {avg_sentiment:.2f}")

        # Animate and Predict
        print("\n📈 Initializing Animated Forecast...")
        predicted_val_usd = plot_animated_graph(price_history, usd)

        print("-" * 50)
        print(f"🎯 AI Prediction for next 24h: ${predicted_val_usd:.2f}")

        # Execute Trade
        wallet_trade(inr, avg_sentiment)

        # Strategy Output
        print("-" * 50)
        if predicted_val_usd > usd and avg_sentiment > 0.05:
            print("💡 STRATEGY: Bullish Move Expected. Recommended: BUY")
        elif predicted_val_usd < usd and avg_sentiment < -0.05:
            print("💡 STRATEGY: Bearish Sentiment. Recommended: SELL/CAUTION")
        else:
            print("💡 STRATEGY: Neutral Market. Recommended: HOLD")
        print("-" * 50)
    else:
        print("❌ Data Fetching Failed.")

if __name__ == "__main__":
    main()