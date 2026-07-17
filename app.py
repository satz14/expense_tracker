from flask import Flask, render_template, request, redirect, send_file
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import pandas as pd
import io

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///expense.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String(20))
    category = db.Column(db.String(100))
    description = db.Column(db.String(250))
    amount = db.Column(db.Float)

with app.app_context():
    db.create_all()


@app.route("/")
def index():

    month = request.args.get("month")

    if month:
        expenses = Expense.query.filter(
            Expense.date.like(f"{month}%")
        ).all()
    else:
        expenses = Expense.query.all()

    total = sum(e.amount for e in expenses)

    categories = {}

    monthly = {}

    for e in expenses:

        categories[e.category] = categories.get(e.category,0)+e.amount

        m = e.date[:7]
        monthly[m]=monthly.get(m,0)+e.amount

    return render_template("index.html",
                           expenses=expenses,
                           total=total,
                           categories=categories,
                           monthly=monthly)


@app.route("/add",methods=["GET","POST"])
def add():

    if request.method=="POST":

        expense=Expense(
            date=request.form["date"],
            category=request.form["category"],
            description=request.form["description"],
            amount=float(request.form["amount"])
        )

        db.session.add(expense)
        db.session.commit()

        return redirect("/")

    return render_template("add.html")


@app.route("/edit/<int:id>",methods=["GET","POST"])
def edit(id):

    expense=Expense.query.get(id)

    if request.method=="POST":

        expense.date=request.form["date"]
        expense.category=request.form["category"]
        expense.description=request.form["description"]
        expense.amount=float(request.form["amount"])

        db.session.commit()

        return redirect("/")

    return render_template("edit.html",expense=expense)


@app.route("/delete/<int:id>")
def delete(id):

    expense=Expense.query.get(id)

    db.session.delete(expense)

    db.session.commit()

    return redirect("/")


@app.route("/export")
def export():

    data=[]

    for e in Expense.query.all():

        data.append({
            "Date":e.date,
            "Category":e.category,
            "Description":e.description,
            "Amount":e.amount
        })

    df=pd.DataFrame(data)

    output=io.BytesIO()

    df.to_excel(output,index=False)

    output.seek(0)

    return send_file(output,
                     download_name="Expenses.xlsx",
                     as_attachment=True)

if __name__=="__main__":
    app.run(debug=True)