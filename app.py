# Darshini's Expense Tracker
# Made by Darshini - Dec 2026
# I made this to track my daily expenses like tiffin, chai, metro etc.

import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import date

# --- Database Setup ---
# I am using sqlite because it's simple and no need to install anything
my_db = sqlite3.connect("expenses.db", check_same_thread=False)
cursor = my_db.cursor()

# Creating table if it doesn't exist already
cursor.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        item TEXT,
        amount INTEGER,
        category TEXT,
        date TEXT
    )
""")
my_db.commit()

# --- HTML Page Design ---
# I designed this myself with simple HTML + CSS
# I wanted it to look clean like a real dashboard

def get_html_page(total, this_month_total, total_items, expense_list, category_bars):
    # This function just returns the full html page
    # I used f-string to put values inside html

    page = f"""
    <html>
    <head>
        <meta charset="utf-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>Darshini | Expense Tracker</title>
        <style>
            * {{ box-sizing: border-box; }}
            body {{ font-family: 'Segoe UI', Arial; background: #f6f7fb; margin: 0; color: #222; }}
            .top {{ background: #111827; color: white; padding: 22px; text-align: center; }}
            .top h1 {{ margin: 0; font-size: 28px; }}
            .top p {{ color: #9ca3af; }}
            .wrap {{ max-width: 950px; margin: 20px auto; padding: 0 15px; }}
            .cards {{ display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 12px; }}
            .card {{ background: white; padding: 16px; border-radius: 16px; text-align: center; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }}
            .card b {{ font-size: 24px; }}
            .pink {{ color: #db2777; }} .blue {{ color: #2563eb; }} .green {{ color: #16a34a; }}
            .grid {{ display: grid; grid-template-columns: 1fr 1.4fr; gap: 15px; margin-top: 15px; }}
            .box {{ background: white; padding: 18px; border-radius: 16px; box-shadow: 0 2px 10px rgba(0,0,0,0.06); }}
            input, select {{ width: 100%; padding: 12px; margin: 7px 0; border: 1px solid #ddd; border-radius: 10px; }}
            button {{ background: #111827; color: white; padding: 12px; border: none; border-radius: 10px; width: 100%; font-size: 16px; cursor: pointer; }}
            button:hover {{ background: #db2777; }}
            .row {{ display: flex; justify-content: space-between; align-items: center; padding: 10px; border-bottom: 1px solid #f0f0f0; }}
            .badge {{ background: #ffe4e6; padding: 4px 10px; border-radius: 20px; font-size: 12px; }}
            .del {{ color: #ef4444; text-decoration: none; font-weight: bold; font-size: 18px; }}
            .bar {{ height: 10px; background: #f3f4f6; border-radius: 10px; overflow: hidden; margin: 4px 0 10px; }}
            .fill {{ height: 100%; background: linear-gradient(90deg, #f472b6, #a855f7); }}
            @media(max-width: 700px) {{ .cards, .grid {{ grid-template-columns: 1fr; }} }}
        </style>
    </head>
    <body>
        <div class="top">
            <h1>💰 Darshini - Smart Expense Tracker</h1>
            <p>Track • Save • Grow | Made with Python</p>
        </div>

        <div class="wrap">
            <div class="cards">
                <div class="card">Total Spent<br><b class="pink">Rs. {total}</b></div>
                <div class="card">This Month<br><b class="blue">Rs. {this_month_total}</b></div>
                <div class="card">Total Items<br><b class="green">{total_items}</b></div>
            </div>

            <div class="grid">
                <div class="box">
                    <h3>➕ Add New Expense</h3>
                    <form action="/add">
                        <input name="item" placeholder="Item - Ex: Tiffin, Chai, Metro" required>
                        <input name="amount" type="number" placeholder="Amount - Ex: 50" required>
                        <select name="category">
                            <option>🍔 Food</option>
                            <option>✈️ Travel</option>
                            <option>🛍️ Shopping</option>
                            <option>📚 Study</option>
                            <option>✨ Other</option>
                        </select>
                        <button>Add Expense ✅</button>
                    </form>
                    <br><a href="/clear">Clear All Data ❌</a>
                </div>

                <div class="box">
                    <h3>📊 Category Wise Report</h3>
                    {category_bars}
                    <h3>🧾 Recent Expenses</h3>
                    {expense_list}
                </div>
            </div>
            <p style="text-align:center;color:#888">Built by Darshini • Python + HTML + CSS + SQLite • 2026</p>
        </div>
    </body>
    </html>
    """
    return page

# --- Main Server Logic ---
class MyHandler(BaseHTTPRequestHandler):

    def do_GET(self):
        # When user adds a new expense
        if self.path.startswith("/add"):
            data = parse_qs(urlparse(self.path).query)
            item_name = data['item'][0]
            amount = int(data['amount'][0])
            category = data['category'][0]
            today = str(date.today())

            cursor.execute("INSERT INTO expenses (item, amount, category, date) VALUES (?, ?, ?, ?)",
                           (item_name, amount, category, today))
            my_db.commit()

            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
            return

        # When user clicks delete button
        if self.path.startswith("/delete"):
            data = parse_qs(urlparse(self.path).query)
            expense_id = data['id'][0]
            cursor.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
            my_db.commit()

            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
            return

        # When user clicks Clear All
        if self.path.startswith("/clear"):
            cursor.execute("DELETE FROM expenses")
            my_db.commit()
            self.send_response(302)
            self.send_header('Location', '/')
            self.end_headers()
            return

        # Normal page load - calculate totals
        total_result = cursor.execute("SELECT SUM(amount) FROM expenses").fetchone()[0]
        total = total_result if total_result else 0

        # This month calculation - I used LIKE to match YYYY-MM
        this_month = str(date.today())[:7] + '%'
        month_result = cursor.execute("SELECT SUM(amount) FROM expenses WHERE date LIKE ?", (this_month,)).fetchone()[0]
        this_month_total = month_result if month_result else 0

        total_items = cursor.execute("SELECT COUNT(*) FROM expenses").fetchone()[0]

        # Getting all expenses, newest first
        all_rows = cursor.execute("SELECT id, item, amount, category, date FROM expenses ORDER BY id DESC").fetchall()

        expense_list = ""
        for row in all_rows:
            # row = (id, item, amount, category, date)
            expense_list += f"""
            <div class='row'>
                <div><b>{row[1]}</b><br><small>{row[4]} • <span class='badge'>{row[3]}</span></small></div>
                <div><b>Rs.{row[2]}</b> <a class='del' href='/delete?id={row[0]}'>✖</a></div>
            </div>
            """
        if expense_list == "":
            expense_list = "No expenses yet. Add one! 🥺"

        # Category wise bars
        category_data = cursor.execute("SELECT category, SUM(amount) FROM expenses GROUP BY category ORDER BY SUM(amount) DESC").fetchall()

        category_bars = ""
        if len(category_data) > 0:
            max_amount = max([c[1] for c in category_data])
            for cat_name, cat_total in category_data:
                width = int(cat_total * 100 / max_amount)
                category_bars += f"<div><b>{cat_name}</b> - Rs.{cat_total}</div><div class='bar'><div class='fill' style='width:{width}%'></div></div>"
        else:
            category_bars = "No data yet"

        # Finally send the page
        final_page = get_html_page(total, this_month_total, total_items, expense_list, category_bars)

        self.send_response(200)
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        self.wfile.write(final_page.encode('utf-8'))

# --- Starting the server ---
print("Website Running... Open http://localhost:8000")
my_server = HTTPServer(('localhost', 8000), MyHandler)
my_server.serve_forever()
