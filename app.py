"""Flask routes for the beginner-friendly Restaurant Management System."""

import os
import re
import sqlite3
from contextlib import closing
from datetime import date, datetime

from flask import Flask, flash, redirect, render_template, request, url_for

import database


BASE_DIR = os.path.abspath(os.path.dirname(__file__))


def create_app(test_config=None):
    """Create the Flask application and initialize its SQLite database."""
    application = Flask(__name__)
    application.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "change-this-development-key"),
        DATABASE=os.environ.get(
            "DATABASE_PATH", os.path.join(BASE_DIR, "restaurant.db")
        ),
    )
    if test_config:
        application.config.update(test_config)
    database.initialize_database(application.config["DATABASE"])

    def database_path():
        return application.config["DATABASE"]

    def validate_food_form(form):
        name = form.get("name", "").strip()
        category = form.get("category", "").strip()
        description = form.get("description", "").strip()
        raw_price = form.get("price", "").strip()
        if not name or not category:
            return None, "Food name and category are required."
        try:
            price = float(raw_price)
        except ValueError:
            return None, "Enter a valid price."
        if price < 0 or price != price or price == float("inf"):
            return None, "Price must be a non-negative number."
        if len(name) > 100 or len(category) > 60 or len(description) > 500:
            return None, "Please keep the food details within the allowed lengths."
        return (name, category, round(price, 2), description), None

    def validate_customer_form(form):
        name = form.get("name", "").strip()
        phone = form.get("phone", "").strip()
        email = form.get("email", "").strip()
        if not name or not phone:
            return None, "Customer name and phone number are required."
        if len(name) > 100 or len(phone) > 20 or len(email) > 120:
            return None, "Please keep customer details within the allowed lengths."
        if not re.fullmatch(r"[0-9+() .-]{7,20}", phone):
            return None, "Enter a valid phone number (7 to 20 characters)."
        if email and (email.count("@") != 1 or "." not in email.rsplit("@", 1)[1]):
            return None, "Enter a valid email address, or leave it blank."
        return (name, phone, email), None

    @application.route("/")
    def dashboard():
        stats = database.fetch_one(
            database_path(),
            """
            SELECT
                (SELECT COUNT(*) FROM orders) AS order_count,
                (SELECT COUNT(*) FROM foods) AS food_count,
                (SELECT COUNT(*) FROM customers) AS customer_count,
                (SELECT COALESCE(SUM(total), 0) FROM orders) AS sales_total
            """,
        )
        recent_orders = database.fetch_all(
            database_path(),
            """
            SELECT orders.id, orders.order_date, orders.total, customers.name
            FROM orders
            JOIN customers ON customers.id = orders.customer_id
            ORDER BY orders.id DESC
            LIMIT 5
            """,
        )
        return render_template("dashboard.html", stats=stats, orders=recent_orders)

    @application.route("/foods", methods=["GET", "POST"])
    def foods():
        if request.method == "POST":
            values, error = validate_food_form(request.form)
            if error:
                flash(error, "danger")
            else:
                database.execute_write(
                    database_path(),
                    "INSERT INTO foods (name, category, price, description) VALUES (?, ?, ?, ?)",
                    values,
                )
                flash("Food item added.", "success")
                return redirect(url_for("foods"))
        food_items = database.fetch_all(
            database_path(), "SELECT * FROM foods ORDER BY category, name"
        )
        return render_template("foods.html", foods=food_items)

    @application.route("/foods/<int:food_id>/edit", methods=["GET", "POST"])
    def edit_food(food_id):
        food = database.fetch_one(
            database_path(), "SELECT * FROM foods WHERE id = ?", (food_id,)
        )
        if food is None:
            flash("Food item not found.", "warning")
            return redirect(url_for("foods"))
        if request.method == "POST":
            values, error = validate_food_form(request.form)
            if error:
                flash(error, "danger")
            else:
                database.execute_write(
                    database_path(),
                    "UPDATE foods SET name = ?, category = ?, price = ?, description = ? WHERE id = ?",
                    values + (food_id,),
                )
                flash("Food item updated.", "success")
                return redirect(url_for("foods"))
        return render_template("food_form.html", food=food, title="Edit food")

    @application.post("/foods/<int:food_id>/delete")
    def delete_food(food_id):
        try:
            connection = database.get_connection(database_path())
            try:
                with connection:
                    connection.execute("DELETE FROM foods WHERE id = ?", (food_id,))
            finally:
                connection.close()
        except sqlite3.IntegrityError:
            flash("This food appears in an order and cannot be deleted.", "danger")
        else:
            flash("Food item deleted, if it existed.", "success")
        return redirect(url_for("foods"))

    @application.route("/menu")
    def menu():
        food_items = database.fetch_all(
            database_path(), "SELECT * FROM foods ORDER BY category, name"
        )
        return render_template("menu.html", foods=food_items)

    @application.route("/customers", methods=["GET", "POST"])
    def customers():
        if request.method == "POST":
            values, error = validate_customer_form(request.form)
            if error:
                flash(error, "danger")
            else:
                database.execute_write(
                    database_path(),
                    "INSERT INTO customers (name, phone, email) VALUES (?, ?, ?)",
                    values,
                )
                flash("Customer added.", "success")
                return redirect(url_for("customers"))
        customer_list = database.fetch_all(
            database_path(), "SELECT * FROM customers ORDER BY name"
        )
        return render_template("customers.html", customers=customer_list)

    @application.route("/customers/<int:customer_id>/edit", methods=["GET", "POST"])
    def edit_customer(customer_id):
        customer = database.fetch_one(
            database_path(),
            "SELECT * FROM customers WHERE id = ?",
            (customer_id,),
        )
        if customer is None:
            flash("Customer not found.", "warning")
            return redirect(url_for("customers"))
        if request.method == "POST":
            values, error = validate_customer_form(request.form)
            if error:
                flash(error, "danger")
            else:
                database.execute_write(
                    database_path(),
                    "UPDATE customers SET name = ?, phone = ?, email = ? WHERE id = ?",
                    values + (customer_id,),
                )
                flash("Customer updated.", "success")
                return redirect(url_for("customers"))
        return render_template(
            "customer_form.html", customer=customer, title="Edit customer"
        )

    @application.post("/customers/<int:customer_id>/delete")
    def delete_customer(customer_id):
        try:
            connection = database.get_connection(database_path())
            try:
                with connection:
                    connection.execute(
                        "DELETE FROM customers WHERE id = ?", (customer_id,)
                    )
            finally:
                connection.close()
        except sqlite3.IntegrityError:
            flash("This customer has order history and cannot be deleted.", "danger")
        else:
            flash("Customer deleted, if they existed.", "success")
        return redirect(url_for("customers"))

    @application.route("/orders")
    def orders():
        order_list = database.fetch_all(
            database_path(),
            """
            SELECT orders.id, orders.order_date, orders.total, customers.name,
                   COUNT(order_items.id) AS item_count
            FROM orders
            JOIN customers ON customers.id = orders.customer_id
            JOIN order_items ON order_items.order_id = orders.id
            GROUP BY orders.id
            ORDER BY orders.id DESC
            """,
        )
        return render_template("orders.html", orders=order_list)

    @application.route("/orders/new", methods=["GET", "POST"])
    def new_order():
        food_items = database.fetch_all(
            database_path(), "SELECT * FROM foods ORDER BY category, name"
        )
        customer_list = database.fetch_all(
            database_path(), "SELECT * FROM customers ORDER BY name"
        )
        if request.method == "POST":
            customer_id = request.form.get("customer_id", type=int)
            food_ids = request.form.getlist("food_id")
            quantities = request.form.getlist("quantity")
            if not customer_id or not database.fetch_one(
                database_path(), "SELECT id FROM customers WHERE id = ?", (customer_id,)
            ):
                flash("Select a valid customer.", "danger")
            elif not food_ids or len(food_ids) != len(quantities):
                flash("Add at least one valid food item to the order.", "danger")
            else:
                selected_items = []
                seen_food_ids = set()
                error = None
                for raw_food_id, raw_quantity in zip(food_ids, quantities):
                    try:
                        food_id = int(raw_food_id)
                        quantity = int(raw_quantity)
                    except (TypeError, ValueError):
                        error = "Choose a valid food item and quantity."
                        break
                    if food_id in seen_food_ids:
                        error = "Each food item can only appear once; change its quantity instead."
                        break
                    if quantity < 1 or quantity > 99:
                        error = "Quantity must be between 1 and 99."
                        break
                    food = database.fetch_one(
                        database_path(),
                        "SELECT id, price FROM foods WHERE id = ?",
                        (food_id,),
                    )
                    if food is None:
                        error = "One of the selected food items no longer exists."
                        break
                    seen_food_ids.add(food_id)
                    selected_items.append((food_id, quantity, food["price"]))

                if error:
                    flash(error, "danger")
                else:
                    total = round(
                        sum(price * quantity for _, quantity, price in selected_items),
                        2,
                    )
                    connection = database.get_connection(database_path())
                    try:
                        with connection:
                            cursor = connection.execute(
                                "INSERT INTO orders (customer_id, total) VALUES (?, ?)",
                                (customer_id, total),
                            )
                            order_id = cursor.lastrowid
                            connection.executemany(
                                """
                                INSERT INTO order_items (order_id, food_id, quantity, unit_price)
                                VALUES (?, ?, ?, ?)
                                """,
                                [
                                    (order_id, food_id, quantity, price)
                                    for food_id, quantity, price in selected_items
                                ],
                            )
                    finally:
                        connection.close()
                    flash("Order created and bill calculated.", "success")
                    return redirect(url_for("order_detail", order_id=order_id))
        return render_template(
            "order_form.html", foods=food_items, customers=customer_list
        )

    @application.route("/orders/<int:order_id>")
    def order_detail(order_id):
        order = database.fetch_one(
            database_path(),
            """
            SELECT orders.*, customers.name AS customer_name, customers.phone,
                   customers.email
            FROM orders
            JOIN customers ON customers.id = orders.customer_id
            WHERE orders.id = ?
            """,
            (order_id,),
        )
        if order is None:
            flash("Order not found.", "warning")
            return redirect(url_for("orders"))
        items = database.fetch_all(
            database_path(),
            """
            SELECT foods.name, order_items.quantity, order_items.unit_price,
                   order_items.quantity * order_items.unit_price AS line_total
            FROM order_items
            JOIN foods ON foods.id = order_items.food_id
            WHERE order_items.order_id = ?
            """,
            (order_id,),
        )
        return render_template("order_detail.html", order=order, items=items)

    @application.route("/reports")
    def reports():
        today = date.today()
        default_start = today.replace(day=1).isoformat()
        start = request.args.get("start", default_start)
        end = request.args.get("end", today.isoformat())
        try:
            start_date = datetime.strptime(start, "%Y-%m-%d").date()
            end_date = datetime.strptime(end, "%Y-%m-%d").date()
            if start_date > end_date:
                raise ValueError
        except ValueError:
            flash("Choose a valid date range with the start on or before the end.", "danger")
            start, end = default_start, today.isoformat()

        report_orders = database.fetch_all(
            database_path(),
            """
            SELECT date(order_date) AS sale_date, COUNT(*) AS order_count,
                   ROUND(SUM(total), 2) AS sales_total
            FROM orders
            WHERE date(order_date) BETWEEN ? AND ?
            GROUP BY date(order_date)
            ORDER BY sale_date DESC
            """,
            (start, end),
        )
        totals = database.fetch_one(
            database_path(),
            """
            SELECT COUNT(*) AS order_count, COALESCE(ROUND(SUM(total), 2), 0) AS sales_total
            FROM orders WHERE date(order_date) BETWEEN ? AND ?
            """,
            (start, end),
        )
        return render_template(
            "reports.html",
            start=start,
            end=end,
            sales=report_orders,
            totals=totals,
        )

    return application


app = create_app()


if __name__ == "__main__":
    app.run(debug=os.environ.get("FLASK_DEBUG") == "1")
