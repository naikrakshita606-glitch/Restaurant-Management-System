# Restaurant Management System

A beginner-friendly restaurant administration project built with Python, Flask, SQLite, Jinja2, HTML, CSS, and Bootstrap 5.

## What the application can do

- View an admin dashboard with order, food, customer, and all-time sales totals.
- Add, view, update, and delete food items, including their category, description, and price.
- Browse the restaurant menu grouped by food category.
- Add, view, update, and delete customers.
- Create an order for a customer with multiple different food items and quantities.
- Calculate each order bill from the current database prices and save the prices used at the time of sale.
- Review order history, print an individual bill, and see daily sales for a selected date range.

## Project files and purpose

| File or folder | Purpose |
| --- | --- |
| `app.py` | Creates the Flask app, validates form data, defines page routes, calculates order totals, and renders templates. |
| `database.py` | Opens SQLite connections, enables foreign keys, creates the schema, and provides small query helpers. |
| `restaurant.db` | Local SQLite database created automatically when the app starts. It is intentionally ignored by Git. |
| `templates/base.html` | Shared page layout, navigation, flash messages, and Bootstrap includes. |
| `templates/dashboard.html` | Admin summary cards and latest orders. |
| `templates/foods.html` | Food item list and add-food form. |
| `templates/food_form.html` | Edit form for an existing food item. |
| `templates/menu.html` | Menu view grouped by food category. |
| `templates/customers.html` | Customer list and add-customer form. |
| `templates/customer_form.html` | Edit form for an existing customer. |
| `templates/orders.html` | Order history with links to individual bills. |
| `templates/order_form.html` | Multi-item order form and browser-side estimate; the server calculates the saved bill again. |
| `templates/order_detail.html` | Saved order bill with a print button. |
| `templates/reports.html` | Date-filtered sales totals and daily report. |
| `static/css/style.css` | Responsive visual styles and print styles for the bill. |
| `tests/test_app.py` | Automated tests for page rendering, server-calculated bills, invalid prices, and order-history protection. |
| `requirements.txt` | Python dependency list (Flask). |
| `.gitignore` | Excludes the local database, virtual environments, and generated files from version control. |

## Database design (presentation notes)

The database has four tables:

1. **foods** stores each dish's name, category, price, and description.
2. **customers** stores customer contact information.
3. **orders** stores one order, its customer, timestamp, and calculated total.
4. **order_items** links multiple food items to one order. It stores quantity and a copy of the unit price at the time of purchase, so changing a menu price later does not rewrite an old bill.

An order has many order-item rows. Foreign keys protect order history from accidental deletion of a food item or customer that has already been used. The order and its item rows are saved in one SQLite transaction, so an incomplete order is not left behind if saving fails.

## Run it in VS Code (Windows PowerShell terminal)

1. Open this folder in VS Code and choose **Terminal → New Terminal**.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use this for the current terminal session, then activate again:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

3. Install Flask:

   ```powershell
   py -m pip install -r requirements.txt
   ```

4. Start the server:

   ```powershell
   py app.py
   ```

5. Open **http://127.0.0.1:5000/** in your browser. The SQLite database and tables are created automatically.
6. To stop the local server, focus its terminal and press **Ctrl+C**.

## First-use walkthrough

1. Open **Food items** and add a few dishes in different categories with prices.
2. Open **Customers** and add a customer with a valid phone number.
3. Choose **Create an order**, select the customer, then add one or more different dishes and quantities.
4. Check the estimated total and submit. The bill page shows the saved quantities, unit prices, and total; use **Print bill** to print it.
5. Visit **Order history**, the dashboard, and **Reports** to review the saved sale.

The application uses USD (`$`) for display. To use another currency, update the currency labels in the templates.

## Run the tests

The tests use Python's built-in `unittest` module and a temporary database; they do not change the normal restaurant database.

```powershell
py -m unittest discover -s tests -v
```

## How to explain the main flow

1. A browser submits a form to a Flask route in `app.py`.
2. The route validates the submitted values and sends SQL values separately from SQL text using `?` placeholders.
3. `database.py` provides a SQLite connection, and the route reads or writes the required records.
4. When creating an order, Flask looks up food prices in the database; it never trusts a price sent by the browser. The order header and all item rows are committed together.
5. Flask passes the results to a Jinja2 template. Bootstrap and the project's CSS make the rendered page responsive.
6. The reports page filters order dates in SQLite and groups sales by day.

## Notes before real-world use

This is a local learning/demo project, not a production deployment. It does not include sign-in, role permissions, CSRF protection, payment processing, or production hosting configuration. Do not expose it publicly or use it for real customer data without adding those protections. For deployment, set a private random `SECRET_KEY`, disable debug mode, and use an appropriate production server.
