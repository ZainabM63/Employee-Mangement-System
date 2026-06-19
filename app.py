import time
import os
import threading
import psycopg2
import psycopg2.extras
from flask import Flask, render_template, request, redirect, url_for, session

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'change-this-in-production')

DB_HOST = os.environ.get('DATABASE_HOST', '192.168.65.3')
DB_NAME = 'management_db'
DB_USER = 'admin'
DB_PASS = 'admin123'


def get_db():
    conn = psycopg2.connect(
        host=DB_HOST,
        database=DB_NAME,
        user=DB_USER,
        password=DB_PASS
    )
    return conn


def init_db():
    time.sleep(5)
    for attempt in range(10):
        try:
            conn = get_db()
            cur = conn.cursor()
            cur.execute('''
                CREATE TABLE IF NOT EXISTS employee (
                    id SERIAL PRIMARY KEY,
                    name VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    department VARCHAR(100) NOT NULL,
                    salary NUMERIC(10, 2) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
            cur.close()
            conn.close()
            print("Database initialized successfully", flush=True)
            return
        except Exception as e:
            print(f"DB init attempt {attempt + 1}/10 failed: {e}", flush=True)
            time.sleep(3)
    print("Failed to initialize database after 10 attempts", flush=True)


@app.route('/')
def login():
    return render_template('login.html')


@app.route('/login', methods=['POST'])
def do_login():
    username = request.form.get('username')
    password = request.form.get('password')
    if username == 'admin' and password == 'admin123':
        session['logged_in'] = True
        return redirect(url_for('dashboard'))
    return render_template('login.html', error='Invalid credentials')


@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        department = request.form.get('department')
        salary = request.form.get('salary')
        cur.execute(
            'INSERT INTO employee (name, email, department, salary) VALUES (%s, %s, %s, %s)',
            (name, email, department, salary)
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('dashboard'))

    cur.execute('SELECT * FROM employee ORDER BY id')
    employees = cur.fetchall()
    cur.close()
    conn.close()
    return render_template('dashboard.html', employees=employees)


@app.route('/update/<int:id>', methods=['GET', 'POST'])
def update(id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db()
    cur = conn.cursor(cursor_factory=psycopg2.extras.DictCursor)

    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        department = request.form.get('department')
        salary = request.form.get('salary')
        cur.execute(
            'UPDATE employee SET name=%s, email=%s, department=%s, salary=%s WHERE id=%s',
            (name, email, department, salary, id)
        )
        conn.commit()
        cur.close()
        conn.close()
        return redirect(url_for('dashboard'))

    cur.execute('SELECT * FROM employee WHERE id=%s', (id,))
    employee = cur.fetchone()
    cur.close()
    conn.close()
    if not employee:
        return redirect(url_for('dashboard'))
    return render_template('update.html', employee=employee)


@app.route('/delete/<int:id>', methods=['POST'])
def delete(id):
    if not session.get('logged_in'):
        return redirect(url_for('login'))

    conn = get_db()
    cur = conn.cursor()
    cur.execute('DELETE FROM employee WHERE id=%s', (id,))
    conn.commit()
    cur.close()
    conn.close()
    return redirect(url_for('dashboard'))


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


@app.route('/health')
def health():
    return {'status': 'healthy'}, 200


if __name__ == '__main__':
    threading.Thread(target=init_db, daemon=True).start()
    app.run(host='0.0.0.0', port=5000, debug=False)
