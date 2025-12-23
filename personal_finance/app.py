import os
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy

# ایجاد و تنظیمات اپلیکیشن
app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///finance.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# مدل دیتابیس برای تراکنش‌ها
class Transaction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    type = db.Column(db.String(50), nullable=False)  # درآمد یا هزینه
    amount = db.Column(db.Float, nullable=False)
    description = db.Column(db.String(200))
    date = db.Column(db.DateTime, default=db.func.now())

# صفحه اصلی که تمام تراکنش‌ها رو نمایش می‌ده
@app.route("/")
def index():
    transactions = Transaction.query.all()
    balance = sum(t.amount if t.type == "income" else -t.amount for t in transactions)
    return render_template("index.html", transactions=transactions, balance=balance)

# صفحه ثبت تراکنش جدید
@app.route("/add", methods=["GET", "POST"])
def add_transaction():
    if request.method == "POST":
        type = request.form["type"]
        amount = request.form["amount"]
        description = request.form["description"]

        # ذخیره تراکنش در دیتابیس
        new_transaction = Transaction(type=type, amount=float(amount), description=description)
        db.session.add(new_transaction)
        db.session.commit()

        flash("Transaction added successfully!", "success")
        return redirect(url_for('index'))

    return render_template("add_transaction.html")

# راه‌اندازی اپلیکیشن
if __name__ == "__main__":
    db.create_all()  # ایجاد جدول‌ها
    app.run(debug=True)
