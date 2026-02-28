from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps
import requests
import base64
from datetime import datetime

app = Flask(__name__)
app.secret_key = "supersecretkey"

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///app.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

EBAY_CLIENT_ID = "ebay_client_id"
EBAY_CLIENT_SECRET = "ebay_client_secret"

# ================= MODELS =================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)

class Coin(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

class PriceHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    coin_name = db.Column(db.String(200))
    price = db.Column(db.Float)
    date = db.Column(db.String(50))

with app.app_context():
    db.create_all()

# ================= LOGIN REQUIRED =================

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

# ================= EBAY TOKEN =================

def get_ebay_token():
    url = "https://api.ebay.com/identity/v1/oauth2/token"
    credentials = f"{EBAY_CLIENT_ID}:{EBAY_CLIENT_SECRET}"
    encoded = base64.b64encode(credentials.encode()).decode()

    headers = {
        "Authorization": f"Basic {encoded}",
        "Content-Type": "application/x-www-form-urlencoded"
    }

    data = {
        "grant_type": "client_credentials",
        "scope": "https://api.ebay.com/oauth/api_scope"
    }

    response = requests.post(url, headers=headers, data=data)

    if response.status_code != 200:
        print(response.text)
        return None

    return response.json().get("access_token")

# ================= EBAY SEARCH =================

def fetch_ebay_data(query):
    token = get_ebay_token()
    if not token:
        print("No token")
        return []

    url = "https://api.ebay.com/buy/browse/v1/item_summary/search"

    headers = {
        "Authorization": f"Bearer {token}"
    }

    params = {
        "q": query,
        "limit": 20
    }

    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        print("eBay API Error:", response.text)
        return []

    data = response.json()

    prices = []

    items = data.get("itemSummaries", [])

    print("FOUND ITEMS:", len(items))  # 🔍 debug

    for item in items:

        # 🔥 пробуємо взяти звичайну ціну
        if "price" in item and "value" in item["price"]:
            try:
                prices.append(float(item["price"]["value"]))
                continue
            except:
                pass

        # 🔥 якщо це аукціон — беремо currentBidPrice
        if "currentBidPrice" in item and "value" in item["currentBidPrice"]:
            try:
                prices.append(float(item["currentBidPrice"]["value"]))
                continue
            except:
                pass

    print("VALID PRICES:", len(prices))  # 🔍 debug

    return prices

# ================= ROUTES =================

@app.route("/")
def home():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

# REGISTER
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username")
        email = request.form.get("email")
        password = request.form.get("password")

        if User.query.filter_by(email=email).first():
            flash("Email already exists", "danger")
            return redirect(url_for("register"))

        hashed = generate_password_hash(password)

        user = User(username=username, email=email, password_hash=hashed)
        db.session.add(user)
        db.session.commit()

        flash("Account created! Please login.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")

# LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid credentials", "danger")
            return redirect(url_for("login"))

        session["user_id"] = user.id
        flash("Welcome back!", "success")
        return redirect(url_for("dashboard"))

    return render_template("login.html")

# DASHBOARD
@app.route("/dashboard")
@login_required
def dashboard():
    coins = Coin.query.filter_by(user_id=session["user_id"]).all()
    return render_template("dashboard.html", coins=coins)

# ADD COIN
@app.route("/add_coin", methods=["POST"])
@login_required
def add_coin():
    coin_name = request.form.get("coin_name")

    prices = fetch_ebay_data(coin_name)

    if not prices:
        flash("No items found on eBay", "danger")
        return redirect(url_for("dashboard"))

    avg_price = sum(prices) / len(prices)

    coin = Coin(name=coin_name, user_id=session["user_id"])
    db.session.add(coin)

    history = PriceHistory(
        coin_name=coin_name,
        price=avg_price,
        date=datetime.now().strftime("%Y-%m-%d")
    )

    db.session.add(history)
    db.session.commit()

    flash(f"{coin_name} added | Avg price: ${round(avg_price,2)}", "success")
    return redirect(url_for("dashboard"))

# PRICE HISTORY API
@app.route("/api/price-history/<coin_name>")
@login_required
def price_history(coin_name):
    data = PriceHistory.query.filter_by(coin_name=coin_name).all()
    return jsonify([{"date": d.date, "price": d.price} for d in data])

# SEARCH SUGGESTIONS
@app.route("/api/search-suggestions")
@login_required
def suggestions():
    query = request.args.get("q")
    token = get_ebay_token()
    if not token:
        return jsonify([])

    url = "https://api.ebay.com/buy/browse/v1/item_summary/search"
    headers = {"Authorization": f"Bearer {token}"}
    params = {"q": query, "limit": "5", "category_ids": "11116"}

    response = requests.get(url, headers=headers, params=params)

    if response.status_code != 200:
        return jsonify([])

    data = response.json()

    return jsonify([
        item.get("title")
        for item in data.get("itemSummaries", [])
    ])

# LOGOUT
@app.route("/logout")
@login_required
def logout():
    session.clear()
    flash("Logged out successfully", "success")
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)