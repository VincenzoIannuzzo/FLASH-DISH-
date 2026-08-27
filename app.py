from flask import Flask, render_template, request, session, redirect
from functools import wraps 
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3 
import requests 


app = Flask(__name__)

connection = sqlite3.connect("flash.db", check_same_thread=False)
db = connection.cursor()

app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

def require_login(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if session.get("user_id") is None: 
            return redirect('/login')
        return f(*args, **kwargs)
    return decorated_function


@app.route('/login', methods=["GET", "POST"])
def login():
    session.clear()

    if request.method == "GET":
        return render_template("login.html")
    else:
        username = request.form.get("username")
        password = request.form.get("password")
        if not username or not password:
            return "USERNAME O PASSWORD MANCANTI"
        
        user = db.execute("SELECT * FROM users WHERE username = ?", [username]).fetchone()

        if not user:
            return "INSERIRE USERNAME"
        elif not check_password_hash(user[2], password):
            return "PASSWORD ERRATA"

        session["user_id"] = user[0]
        return redirect('/')
        

@app.route('/register', methods=["GET", "POST"])
def register(): 
    session.clear()

    if request.method == "GET":
        return render_template("register.html")
    else:
        username = request.form.get("username")
        password = request.form.get("password")
        confirmation = request.form.get("confirmation")
        if not username or not password or not confirmation:
            return "USERNAME O PASSWORD MANCANTI"

        check = db.execute("SELECT * FROM users WHERE username = ?", [username]).fetchall()
        if len(check) != 0:
            return "USERNAME NON UTILIZZABILE"
        elif password != confirmation:
            return "ERRORE PASSWORD E CONFERMA DEVONO COMBACIARE" 
        else:
            db.execute("INSERT INTO users (username, hash) VALUES (?,?)", 
            [username, generate_password_hash(password)])
            connection.commit()
        
        return redirect('/login')

@app.route('/')
@require_login 
def index():
    items = db.execute("SELECT item FROM items WHERE user_id = ?", [session["user_id"]]).fetchall()
    return render_template("index.html", items=items)


@app.route('/items', methods=["GET", "POST"])
@require_login
def modify():
    if request.method == "GET":
        return render_template("items.html")
    else:
        item = request.form.get("item")
        action = request.form.get("what")
        if item:
            item = item.lower().strip()
        else:
            return "INSERIRE UN INGREDIENTE"
        
        check = db.execute("SELECT item FROM items WHERE user_id = ? AND item = ?", [session["user_id"], item]).fetchall()
        if action == "insert": 
            if len(check) != 0:
                return "ERRORE: INGREDIENTE GIà PRESENTE"
            db.execute("INSERT INTO items (user_id, item) VALUES (?,?)", 
            [session["user_id"], item])
            connection.commit()
        else:
            if len(check) == 0:
                return "ERRORE: INGREDIENTE NON PRESENTE"
            db.execute("DELETE FROM items WHERE user_id = ? AND item = ?", [session["user_id"], item])
            connection.commit()

        return redirect('/items')
        