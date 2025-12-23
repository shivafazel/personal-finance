import os

from cs50 import SQL
from flask import Flask, flash, redirect, render_template, request, session
from flask_session import Session
from werkzeug.security import check_password_hash, generate_password_hash

from helpers import apology, login_required, lookup, usd

# Configure application
app = Flask(__name__)

# Custom filter
app.jinja_env.filters["usd"] = usd

# Configure session to use filesystem (instead of signed cookies)
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Configure CS50 Library to use SQLite database
db = SQL("sqlite:///finance.db")


@app.after_request
def after_request(response):
    """Ensure responses aren't cached"""
    response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
    response.headers["Expires"] = 0
    response.headers["Pragma"] = "no-cache"
    return response


# app.py

@app.route("/")
@login_required
def index():
    """Show portfolio of stocks"""
    user_id = session["user_id"]

    # گرفتن سهام‌های کاربر
    rows = db.execute("""
        SELECT symbol, SUM(shares) as total_shares
        FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING total_shares > 0
    """, user_id)

    holdings = []
    total = 0

    # محاسبه ارزش هر سهام و جمع کل
    for row in rows:
        stock = lookup(row["symbol"])
        value = row["total_shares"] * stock["price"]
        total += value
        holdings.append({
            "symbol": row["symbol"],
            "shares": row["total_shares"],
            "price": stock["price"],
            "value": value
        })

    # موجودی نقدی کاربر
    cash = db.execute("SELECT cash FROM users WHERE id = ?", user_id)[0]["cash"]

    return render_template("index.html", holdings=holdings, cash=cash, total=total+cash)



# app.py

@app.route("/buy", methods=["GET", "POST"])
@login_required
def buy():
    """Buy shares of stock"""
    if request.method == "POST":

        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        if not symbol:
            return apology("missing symbol")

        stock = lookup(symbol)
        if stock is None:
            return apology("invalid symbol")

        try:
            shares = int(shares)
            if shares <= 0:
                raise ValueError
        except:
            return apology("shares must be positive integer")

        # بررسی موجودی کاربر
        user_id = session["user_id"]
        cash = db.execute("SELECT cash FROM users WHERE id = ?", user_id)[0]["cash"]

        cost = shares * stock["price"]
        if cost > cash:
            return apology("can't afford")

        # بروزرسانی موجودی کاربر و ثبت خرید در دیتابیس
        db.execute(
            "UPDATE users SET cash = cash - ? WHERE id = ?",
            cost, user_id
        )

        db.execute(
            "INSERT INTO transactions (user_id, symbol, shares, price, type) VALUES (?, ?, ?, ?, 'BUY')",
            user_id, stock["symbol"], shares, stock["price"]
        )

        return redirect("/")  # بعد از خرید به صفحه اصلی برگشت داده می‌شود

    else:
        return render_template("buy.html")  # اگر GET باشد، فرم خرید نمایش داده می‌شود


# app.py

@app.route("/history")
@login_required
def history():
    """Show history of transactions"""
    rows = db.execute("""
        SELECT symbol, shares, price, type, time
        FROM transactions
        WHERE user_id = ?
        ORDER BY time DESC
    """, session["user_id"])

    return render_template("history.html", rows=rows)



@app.route("/login", methods=["GET", "POST"])
def login():
    """Log user in"""

    # Forget any user_id
    session.clear()

    # User reached route via POST (as by submitting a form via POST)
    if request.method == "POST":
        # Ensure username was submitted
        if not request.form.get("username"):
            return apology("must provide username", 403)

        # Ensure password was submitted
        elif not request.form.get("password"):
            return apology("must provide password", 403)

        # Query database for username
        rows = db.execute(
            "SELECT * FROM users WHERE username = ?", request.form.get("username")
        )

        # Ensure username exists and password is correct
        if len(rows) != 1 or not check_password_hash(
            rows[0]["hash"], request.form.get("password")
        ):
            return apology("invalid username and/or password", 403)

        # Remember which user has logged in
        session["user_id"] = rows[0]["id"]

        # Redirect user to home page
        return redirect("/")

    # User reached route via GET (as by clicking a link or via redirect)
    else:
        return render_template("login.html")


@app.route("/logout")
def logout():
    """Log user out"""

    # Forget any user_id
    session.clear()

    # Redirect user to login form
    return redirect("/")


# app.py

@app.route("/quote", methods=["GET", "POST"])
@login_required
def quote():
    """Get stock quote."""
    if request.method == "POST":

        symbol = request.form.get("symbol")
        if not symbol:
            return apology("missing symbol")

        stock = lookup(symbol)
        if stock is None:
            return apology("invalid symbol")

        return render_template("quoted.html", stock=stock)  # نمایش قیمت سهام

    else:
        return render_template("quote.html")  # فرم جستجوی نماد سهام



# app.py

@app.route("/register", methods=["GET", "POST"])
def register():
    """Register user"""
    if request.method == "POST":

        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")

        if not username:
            return apology("must provide username")
        if not password or not confirmation:
            return apology("must provide password")
        if password != confirmation:
            return apology("passwords must match")

        # Hash کردن رمز عبور
        hash_pw = generate_password_hash(password)

        try:
            # اضافه کردن کاربر به دیتابیس
            db.execute(
                "INSERT INTO users (username, hash) VALUES (?, ?)",
                username, hash_pw
            )
        except ValueError:
            return apology("username already exists")  # اگر نام کاربری تکراری باشد

        return redirect("/login")  # پس از ثبت‌نام به صفحه ورود هدایت می‌شود

    else:
        return render_template("register.html")  # اگر درخواست GET باشد، فرم ثبت‌نام نمایش داده می‌شود


# app.py

@app.route("/sell", methods=["GET", "POST"])
@login_required
def sell():
    """Sell shares of stock"""
    user_id = session["user_id"]

    # دریافت سهام‌های خریداری‌شده توسط کاربر
    symbols = db.execute("""
        SELECT symbol FROM transactions
        WHERE user_id = ?
        GROUP BY symbol
        HAVING SUM(shares) > 0
    """, user_id)

    if request.method == "POST":

        symbol = request.form.get("symbol")
        shares = request.form.get("shares")

        if not symbol:
            return apology("missing symbol")

        owned = db.execute("""
            SELECT SUM(shares) as total
            FROM transactions
            WHERE user_id = ? AND symbol = ?
        """, user_id, symbol)[0]["total"]

        try:
            shares = int(shares)
            if shares <= 0 or shares > owned:
                raise ValueError
        except:
            return apology("invalid shares")

        stock = lookup(symbol)
        revenue = shares * stock["price"]

        db.execute(
            "UPDATE users SET cash = cash + ? WHERE id = ?",
            revenue, user_id
        )

        db.execute(
            "INSERT INTO transactions (user_id, symbol, shares, price, type) VALUES (?, ?, ?, ?, 'SELL')",
            user_id, symbol, -shares, stock["price"]
        )

        return redirect("/")

    else:
        return render_template("sell.html", symbols=symbols)

