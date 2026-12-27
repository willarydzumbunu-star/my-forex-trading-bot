import urllib.request, csv, io

def get_closes(symbol):
    url = f"https://stooq.com/q/d/l/?s={symbol}&i=d"
    data = urllib.request.urlopen(url).read().decode()
    rows = list(csv.DictReader(io.StringIO(data)))
    return [float(r["Close"]) for r in rows if r["Close"] != "N/D"]

def ai_score(closes):
    price = closes[-1]
    ma20 = sum(closes[-20:]) / 20
    ma50 = sum(closes[-50:]) / 50
    gains = [max(closes[i]-closes[i-1],0) for i in range(-14,0)]
    losses = [max(closes[i-1]-closes[i],0) for i in range(-14,0)]
    rsi = 100 - (100/(1+(sum(gains)/14)/((sum(losses)/14) or 0.0001)))
    score, reasons = 0, []
    if ma20 > ma50: score += 30; reasons.append("Trend UP +30")
    else: score -= 30; reasons.append("Trend DOWN -30")
    if closes[-1] > closes[-2]: score += 20; reasons.append("Green candle +20")
    else: score -= 20; reasons.append("Red candle -20")
    if 45 < rsi < 65: score += 20; reasons.append(f"RSI healthy {rsi:.0f} +20")
    elif 35 < rsi < 55: score -= 20; reasons.append(f"RSI weak {rsi:.0f} -20")
    if abs(price-ma20)/price < 0.002: score += 15; reasons.append("At MA +15")
    if price > ma20: score += 15; reasons.append("Above MA +15")
    else: score -= 15; reasons.append("Below MA -15")
    return price, rsi, score, reasons

for name, symbol in [("EURUSD","eurusd"),("GBPUSD","gbpusd"),("GOLD","xauusd")]:
    try:
        price, rsi, score, reasons = ai_score(get_closes(symbol))
        decision = "BUY" if score >= 60 else "SELL" if score <= -60 else "WAIT"
        print(f"\n{name} {price:.5f} | RSI {rsi:.1f} | AI SCORE {score}/100")
        print(" | ".join(reasons))
        print(f"AI DECISION: {decision}")
    except Exception as e:
        print(name, "error", e)
