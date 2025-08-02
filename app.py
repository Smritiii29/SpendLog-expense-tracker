from flask import Flask, render_template, request, redirect, url_for, session, send_file
import sqlite3, os, csv
from datetime import datetime
from calendar import month_name

app = Flask(__name__)
app.secret_key = 'supersecretkey'

# Initialize the database
def init_db():
    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS expenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date TEXT NOT NULL,
                    amount REAL NOT NULL,
                    purpose TEXT NOT NULL
                )''')
    conn.commit()
    conn.close()

@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == 'family' and password == '1234':
            session['logged_in'] = True
            return redirect(url_for('dashboard'))
        else:
            return render_template('login.html', error='Invalid credentials')
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("SELECT date, amount, purpose FROM expenses ORDER BY date DESC")
    expenses = c.fetchall()
    c.execute("SELECT SUM(amount) FROM expenses")
    total = c.fetchone()[0] or 0.0
    conn.close()

    return render_template('dashboard.html', expenses=expenses, total=total)

@app.route('/add', methods=['POST'])
def add():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    date = request.form['date']
    amount = float(request.form['amount'])
    purpose = request.form['purpose']

    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("INSERT INTO expenses (date, amount, purpose) VALUES (?, ?, ?)", (date, amount, purpose))
    conn.commit()
    conn.close()
    return redirect(url_for('dashboard'))

@app.route('/download')
def download_report():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    now = datetime.now()
    month = now.strftime('%m')
    year = now.strftime('%Y')
    filename = f"{month_name[int(month)]}_{year}_report.csv"
    filepath = os.path.join('monthly_logs', filename)

    conn = sqlite3.connect('expenses.db')
    c = conn.cursor()
    c.execute("SELECT * FROM expenses WHERE strftime('%m', date) = ? AND strftime('%Y', date) = ?", (month, year))
    rows = c.fetchall()
    conn.close()

    os.makedirs('monthly_logs', exist_ok=True)

    with open(filepath, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(['ID', 'Date', 'Amount', 'Purpose'])
        writer.writerows(rows)

    return send_file(filepath, as_attachment=True)

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
