# Darshini Expense Tracker - Built with Python
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from datetime import date

# Database Setup
conn = sqlite3.connect("expenses.db", check_same_thread=False)
cur = conn.cursor()
cur.execute("CREATE TABLE IF NOT EXISTS expenses (id INTEGER PRIMARY KEY, item TEXT, amount INTEGER, category TEXT, date TEXT)")
conn.commit()

# Website Design
PAGE = """
<html><head><meta charset="utf-8"><title>Darshini Expense Tracker</title>
<style>body{font-family:Arial;background:#fff0f5;text-align:center}h1{color:#ff4d88}
.box{background:white;width:350px;margin:20px auto;padding:20px;border-radius:15px}
input,select{padding:10px;margin:5px;width:90%;border-radius:8px;border:1px solid pink}
button{background:#ff4d88;color:white;padding:12px;border:none;border-radius:10px;width:95%}
.item{background:#fff0f5;padding:10px;margin:8px;border-radius:10px;display:flex;justify-content:space-between}
</style></head><body>
<h1>💰 Darshini Expense Tracker</h1><p>Track your daily expenses easily</p>
<div class="box"><h3>Add Expense</h3><form action="/add">
<input name="item" placeholder="Item - Ex: Chai" required><br>
<input name="amount" type="number" placeholder="Amount" required><br>
<select name="category"><option>Food</option><option>Travel</option><option>Shopping</option><option>Other</option></select><br><br>
<button>Add Expense ✅</button></form></div>
<div class="box"><h2>Total: Rs. TOTAL</h2><h3>This Month: Rs. MONTH</h3><p>LIST</p><a href="/clear" style="color:red">Clear All</a></div>
<p>Made by Darshini using Python</p></body></html>
"""

# Website Logic
class App(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlparse(self.path).path
        q = parse_qs(urlparse(self.path).query)

        # Add Expense
        if path == "/add":
            cur.execute("INSERT INTO expenses VALUES (NULL,?,?,?,?)", (q['item'][0], int(q['amount'][0]), q['category'][0], str(date.today())))
            conn.commit()
            return self.redirect()
        # Delete One
        if path == "/delete":
            cur.execute("DELETE FROM expenses WHERE id=?", (q['id'][0],)); conn.commit()
            return self.redirect()
        # Clear All
        if path == "/clear":
            cur.execute("DELETE FROM expenses"); conn.commit()
            return self.redirect()

        total = cur.execute("SELECT SUM(amount) FROM expenses").fetchone()[0] or 0
        month = cur.execute("SELECT SUM(amount) FROM expenses WHERE date LIKE ?", (str(date.today())[:7]+'%',)).fetchone()[0] or 0
        rows = cur.execute("SELECT * FROM expenses ORDER BY id DESC").fetchall()
        lst = "".join([f"<div class='item'><span>{r[1]} - Rs.{r[2]} ({r[3]})</span><a href='/delete?id={r[0]}'>❌</a></div>" for r in rows]) or "No expenses yet. Add one! 🥺"
        page = PAGE.replace("TOTAL", str(total)).replace("MONTH", str(month)).replace("LIST", lst)
        self.send_response(200); self.send_header('Content-type','text/html; charset=utf-8'); self.end_headers()
        self.wfile.write(page.encode('utf-8'))

    def redirect(self):
        self.send_response(302); self.send_header('Location','/'); self.end_headers()

print("Website Running... Open http://localhost:8000")
HTTPServer(('localhost', 8000), App).serve_forever()