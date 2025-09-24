from flask import Flask, render_template, request, redirect, url_for, session
import mysql.connector
import os

app = Flask(__name__)
app.secret_key = 'secret123'
app.config['TEMPLATES_AUTO_RELOAD'] = True

db = mysql.connector.connect(
    host=os.getenv('DB_HOST', 'mariadb'),
    user=os.getenv('DB_USER', 'user'),
    password=os.getenv('DB_PASS', 'password'),
    database=os.getenv('DB_NAME', 'testdb')
)
cursor = db.cursor()

@app.context_processor
def inject_user():
    return dict(current_user=session.get('username'))

@app.route('/')
def index():
    backend_addr = os.getenv("BACKEND_ADDR", "unknown")
    return render_template('index.html', backend_addr=backend_addr)

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        username=request.form['username']
        password=request.form['password']
        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s",(username,password))
        user=cursor.fetchone()
        if user:
            session['username']=username
            return redirect('/')
        else:
            return "Sai thông tin"
    return render_template('login.html')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username=request.form['username']
        password=request.form['password']
        cursor.execute("INSERT INTO users (username,password) VALUES (%s,%s)",(username,password))
        db.commit()
        return redirect('/login')
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.pop('username', None)  # xóa session
    return redirect(url_for('index'))

if __name__=='__main__':
    host = '0.0.0.0'
    port = int(os.getenv('APP_PORT', '5000'))
    app.run(host=host, port=port)
