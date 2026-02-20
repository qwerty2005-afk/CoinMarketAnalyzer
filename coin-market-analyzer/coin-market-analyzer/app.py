# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, url_for, jsonify
import threading
import plotly
import plotly.graph_objs as go
import json

from db import init_db, add_coin, get_coins, save_price, get_history
from services.ebay_service import fetch_prices
from config import OCCASION_THRESHOLD, ALERT_INTERVAL, COINS_LIST

from dataclasses import dataclass
from typing import Optional

app = Flask(__name__)

# ================= Dataclass =================
@dataclass
class PriceResult:
    coin_id: int
    coin: str
    min_price: Optional[float]
    max_price: Optional[float]
    avg_price: Optional[float]

# ================= Analiza ===================
def analyze_coin(coin_id, coin_name) -> PriceResult:
    prices = fetch_prices(coin_name)

    if not prices:
        return PriceResult(coin_id, coin_name, None, None, None)

    min_p = min(prices)
    max_p = max(prices)
    avg_p = round(sum(prices) / len(prices), 2)

    save_price(coin_id, min_p, max_p, avg_p)

    return PriceResult(coin_id, coin_name, min_p, max_p, avg_p)


def check_occasion(result: PriceResult):
    if result.min_price is None or result.avg_price is None:
        return False
    return result.min_price < result.avg_price * OCCASION_THRESHOLD


# ================= Scheduler ===================
def scheduled_analysis():
    with app.app_context():
        coins = get_coins()
        for coin_id, coin_name in coins:
            analyze_coin(coin_id, coin_name)

    threading.Timer(ALERT_INTERVAL, scheduled_analysis).start()


# ================= Flask Routes ===================
@app.route("/", methods=["GET", "POST"])
def index():
    error = None

    if request.method == "POST":
        name = request.form.get("coin_name")

        if name and name.strip():
            name = name.strip()

            # 🔎 WALIDACJA – sprawdzamy czy istnieje na eBay
            prices = fetch_prices(name)

            if not prices:
                error = "❌ Nie znaleziono ofert na eBay."
            elif len(prices) < 5:
                error = "❌ Za mało ofert — to może nie być prawdziwa moneta."
            elif sum(prices)/len(prices) < 5:
                error = "❌ Oferty mają podejrzanie niską cenę."
            else:
              add_coin(name)
              return redirect(url_for("index"))

    coins = get_coins()
    results = []
    alerts = []

    for coin_id, coin_name in coins:
        history = get_history(coin_id)

        if history:
            min_price, max_price, avg_price, date = history[-1]

            result = PriceResult(
                coin_id, coin_name, min_price, max_price, avg_price
            )

            results.append(result)

            if check_occasion(result):
                alerts.append(result)

    return render_template(
        "index.html",
        coins=results,
        alerts=alerts,
        error=error
    )


# ================= WYKRES ===================
@app.route("/plot/<int:coin_id>")
def plot_coin(coin_id):
    history = get_history(coin_id)

    if not history:
        return "Brak danych"

    dates = []
    avg_prices = []
    min_prices = []

    for row in history:
        min_p, max_p, avg_p, date = row
        if min_p is None or avg_p is None:
            continue

        dates.append(date)
        avg_prices.append(avg_p)
        min_prices.append(min_p)

    # TYLKO AKTUALNA OKAZJA
    occasion_x = []
    occasion_y = []

    last_min, last_max, last_avg, last_date = history[-1]

    if last_min and last_avg and last_min < last_avg * OCCASION_THRESHOLD:
        occasion_x.append(last_date)
        occasion_y.append(last_min)

    trace_avg = go.Scatter(x=dates, y=avg_prices, mode="lines+markers", name="Średnia")
    trace_min = go.Scatter(x=dates, y=min_prices, mode="lines+markers", name="Min")
    trace_occasion = go.Scatter(
        x=occasion_x,
        y=occasion_y,
        mode="markers",
        name="🔥 Aktualna okazja",
        marker=dict(size=18, color="lime", symbol="star")
    )

    data = [trace_avg, trace_min, trace_occasion]

    graphJSON = json.dumps(data, cls=plotly.utils.PlotlyJSONEncoder)

    return render_template("plot.html", graphJSON=graphJSON, coin_id=coin_id)


# ================= LIVE DATA ===================
@app.route("/plot_data/<int:coin_id>")
def plot_data(coin_id):
    history = get_history(coin_id)

    if not history:
        return jsonify({})

    dates = []
    avg_prices = []
    min_prices = []

    for row in history:
        min_p, max_p, avg_p, date = row
        if min_p is None or avg_p is None:
            continue

        dates.append(date)
        avg_prices.append(avg_p)
        min_prices.append(min_p)

    return jsonify({
        "dates": dates,
        "avg_prices": avg_prices,
        "min_prices": min_prices
    })


# ================= MAIN ===================
if __name__ == "__main__":
    init_db()

    for coin in COINS_LIST:
        add_coin(coin)

    scheduled_analysis()
    app.run(debug=True)
