import urllib.request, json

def get_closes(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}?range=6mo&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req).read())
    closes = data["chart"]["result"][0]["indicators"]["quote"][0]["close"]
    return [c for c in closes if c is not None]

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
    if closes[-1] > closes[-2]: score += 20; reasons.append("Green +20")
    else: score -= 20; reasons.append("Red -20")
    if 45 < rsi < 65: score += 20; reasons.append(f"RSI {rsi:.0f} +20")
    elif 35 < rsi < 55: score -= 20; reasons.append(f"RSI {rsi:.0f} -20")
    if price > ma20: score += 15; reasons.append("Above MA +15")
    else: score -= 15; reasons.append("Below MA -15")
    return price, rsi, score, reasons

markets = [
    ("EURUSD","EURUSD=X"), ("GBPUSD","GBPUSD=X"),
    ("GOLD","GC=F"), ("SILVER","SI=F"),
    ("BTCUSD","BTC-USD"), ("ETHUSD","ETH-USD"),
    ("SOLUSD","SOL-USD"), ("XRPUSD","XRP-USD"),
    ("US30","^DJI"), ("NAS100","^IXIC"),
    ("SP500","^GSPC"), ("OIL","CL=F")
]

print("=== TRADING AI PRO v3 - ALL MARKETS ===")
best = None
for name, symbol in markets:
    try:
        price, rsi, score, reasons = ai_score(get_closes(symbol))
        decision = "BUY" if score >= 60
