from flask import Flask, render_template, request, redirect, session
import sqlite3

app = Flask(__name__)
app.secret_key = "secret123"

# Connect DB
def get_db():
    return sqlite3.connect("database.db")

def create_tables():
    db = get_db()
    db.execute('''CREATE TABLE IF NOT EXISTS users 
                  (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                   name TEXT NOT NULL, 
                   email TEXT NOT NULL UNIQUE, 
                   password TEXT NOT NULL)''')
    
    db.execute('''CREATE TABLE IF NOT EXISTS jobs 
                  (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                   title TEXT NOT NULL, 
                   company TEXT NOT NULL)''')
    
    db.execute('''CREATE TABLE IF NOT EXISTS applications 
                  (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                   job_id INTEGER, 
                   user TEXT)''')
    db.commit()

# Home/Login
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password)).fetchone()

        if user:
            session["user"] = email
            return redirect("/dashboard")
    return render_template("login.html")

# Register
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        db = get_db()
        db.execute("INSERT INTO users (name,email,password) VALUES (?,?,?)", (name, email, password))
        db.commit()
        return redirect("/")
    return render_template("register.html")

# Dashboard
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")
    return render_template("dashboard.html")

# Jobs Page
@app.route("/jobs")
def jobs():
    db = get_db()
    jobs = db.execute("SELECT * FROM jobs").fetchall()
    return render_template("jobs.html", jobs=jobs)

# Add Job (Admin)
@app.route("/add_job", methods=["POST"])
def add_job():
    title = request.form["title"]
    company = request.form["company"]

    db = get_db()
    db.execute("INSERT INTO jobs (title,company) VALUES (?,?)", (title, company))
    db.commit()
    return redirect("/jobs")

# Apply Job
@app.route("/apply/<int:id>")
def apply(id):
    if "user" not in session:
        return redirect("/")
    
    db = get_db()
    db.execute("INSERT INTO applications (job_id,user) VALUES (?,?)", (id, session["user"]))
    db.commit()
    return "Applied Successfully!"

# Run

if __name__ == "__main__":
    create_tables()   
    app.run(debug=True)