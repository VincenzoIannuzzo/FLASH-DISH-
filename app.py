from flask import Flask, render_template, request, session, redirect
from functools import wraps 
from flask_session import Session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3 
import requests 
import os 
from dotenv import load_dotenv

load_dotenv()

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
            return render_template("error.html", message="Missing username or password")
        
        user = db.execute("SELECT * FROM users WHERE username = ?", [username]).fetchone()

        if not user:
            return render_template("error.html", message="Missing username")
        elif not check_password_hash(user[2], password):
            return render_template("error.html", message="Wrong password")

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
            return render_template("error.html", message="Missing username or password")

        check = db.execute("SELECT * FROM users WHERE username = ?", [username]).fetchall()
        if len(check) != 0:
            return render_template("error.html", message="Invalid username")
        elif password != confirmation:
            return render_template("error.html", message="Password and confirmation must be the same") 
        else:
            db.execute("INSERT INTO users (username, hash) VALUES (?,?)", 
            [username, generate_password_hash(password)])
            connection.commit()
        
        rows = db.execute("SELECT id FROM users WHERE username = ?", [username]).fetchone()
        session["user_id"] = rows[0]
        return redirect('/')

@app.route('/')
@require_login 
def index():
    items_tuples = db.execute("SELECT item FROM items WHERE user_id = ?", [session["user_id"]]).fetchall()
    items = [i[0] for i in items_tuples]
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
            return render_template("error.html", message="Select an ingredient")
        
        check = db.execute("SELECT item FROM items WHERE user_id = ? AND item = ?", [session["user_id"], item]).fetchall()
        if action == "insert": 
            if len(check) != 0:
                return render_template("error.html", message="Ingredient already in pantry")
            db.execute("INSERT INTO items (user_id, item) VALUES (?,?)", 
            [session["user_id"], item])
            connection.commit()
        else:
            if len(check) == 0:
                return render_template("error.html", message="Ingredient not in pantry")
            db.execute("DELETE FROM items WHERE user_id = ? AND item = ?", [session["user_id"], item])
            connection.commit()

        return redirect('/items')


@app.route('/logout')
@require_login
def logout():
    session.clear()
    return redirect('/')


@app.route('/cook', methods=["GET", "POST"])
@require_login
def find_recipe():
    if request.method == "GET":
        return render_template("cook.html")

    else:
        items_tuple = db.execute("SELECT item FROM items WHERE user_id = ?", [session["user_id"]]).fetchall()
        if len(items_tuple) == 0:
            return render_template("error.html", message="Pantry is empty!")
        
        items_list = [i[0] for i in items_tuple]
        items = ",".join(items_list)

        url = "https://api.spoonacular.com/recipes/findByIngredients"

        parameters = {
            "apiKey": os.getenv("API_KEY"),
            "ingredients": items,
            "number": 5,
            "ignorePantry": True
        }

        answer = requests.get(url, params=parameters)
        recipes_json = answer.json()

        recipes = []
        for recipe in recipes_json: 
            owned = []
            for ingredient in recipe["usedIngredients"]:
                if ingredient.get("nameClean"):
                    owned.append(ingredient["nameClean"])
                else:
                    owned.append(ingredient["name"])

            unowned = []
            for ingredient in recipe["missedIngredients"]:
                if ingredient.get("nameClean"):
                    unowned.append(ingredient["nameClean"])
                else:
                    unowned.append(ingredient["name"])

            recipe = {
                "title": recipe["title"], 
                "owned": owned, 
                "unowned": unowned,
                "id": recipe["id"]
            }
            recipes.append(recipe)

        return render_template('cook.html', recipes=recipes)


@app.route('/recipe/<recipe_id>')
@require_login
def recipe_detail(recipe_id):
    url = f"https://api.spoonacular.com/recipes/{recipe_id}/information"

    parameters = {
        "apiKey": os.getenv("API_KEY")
    }

    answer = requests.get(url, params=parameters)
    details = answer.json()

    return render_template("recipe.html", details=details)
    