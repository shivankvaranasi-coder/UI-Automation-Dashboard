from flask import Flask, render_template, request, jsonify, redirect,session
from flask_pymongo import PyMongo
from bson.objectid import ObjectId
import bcrypt
from datetime import datetime
import subprocess
import os

app = Flask(__name__)
app.secret_key="ui_automator_dashboard_secret"

app.config["MONGO_URI"] = "mongodb://localhost:27017/scriptdb"

mongo = PyMongo(app)
db = mongo.db


# -----------------------------
# Lets us make the home page
# -----------------------------
@app.route('/')
def home():
    return render_template('login.html')

#Lets us make a login page
@app.route('/login',methods=['POST'])
def login():
    username=request.form.get("username")
    password=request.form.get("password")
    user=db.users.find_one({
        "username":username
    })
    if user and bcrypt.checkpw(
        password.encode('utf-8'),
        user["password"]
    ):
        session["logged_in"]=True
        session["username"]=user["username"]
        session["role"]=user["role"]
        return redirect('/dashboard')
    return "Invalid Username and Password"






# -----------------------------
# DASHBOARD
# -----------------------------
@app.route('/dashboard')
def dashboard():
    if not session.get("logged_in"):
        return redirect('/')

    scripts = list(db.scripts.find())

    return render_template(
        'dashboard.html',
        scripts=scripts
    )


# -----------------------------
# ADD SCRIPT PAGE
# -----------------------------
@app.route('/addscript')
def add_script_page():
    return render_template('addscript.html')

# -----------------------------
# SAVE SCRIPT
# -----------------------------
@app.route('/scripts', methods=['POST'])
def save_script():

    name = request.form.get("name")
    filename = request.form.get("filename")
    description = request.form.get("description")

    if not name:
        return "Script name required"

    db.scripts.insert_one({
        "name": name,
        "filename": filename,
        "description": description
    })

    return redirect('/dashboard')


# -----------------------------
# GET ALL SCRIPTS
# -----------------------------
@app.route('/scripts', methods=['GET'])
def get_scripts():

    scripts = []

    for script in db.scripts.find():

        scripts.append({
            "id": str(script["_id"]),
            "name": script["name"],
            "description": script.get("description", ""),
            "filename": script["filename"]
        })

    return jsonify(scripts)


# -----------------------------
# GET SINGLE SCRIPT
# -----------------------------
@app.route('/scripts/<id>')
def get_script(id):

    script = db.scripts.find_one({
        "_id": ObjectId(id)
    })

    if not script:
        return jsonify({
            "success": False
        }), 404

    return jsonify({
        "id": str(script["_id"]),
        "name": script["name"],
        "description": script.get("description"),
        "filename": script["filename"]
    })
#How 


# -----------------------------
# UPDATE SCRIPT
# -----------------------------
@app.route('/scripts/<id>', methods=['PUT'])
def update_script(id):

    data = request.get_json()

    db.scripts.update_one(
        {"_id": ObjectId(id)},
        {
            "$set": {
                "name": data.get("name"),
                "description": data.get("description"),
                "filename": data.get("filename")
            }
        }
    )

    return jsonify({
        "success": True
    })


# -----------------------------
# DELETE SCRIPT
# -----------------------------
@app.route('/scripts/<id>', methods=['DELETE'])
def delete_script(id):

    db.scripts.delete_one({
        "_id": ObjectId(id)
    })

    return jsonify({
        "success": True
    })


# -----------------------------
# RUN SCRIPT
# -----------------------------
@app.route('/run/<id>', methods=['POST'])
def run_script(id):

    script = db.scripts.find_one({
        "_id": ObjectId(id)
    })

    if not script:
        return jsonify({
            "success": False,
            "message": "Script not found"
        }), 404

    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

    filename = os.path.join(
        BASE_DIR,
        "scripts",
        script["filename"]
    )

    print("Running:", filename)
    print("Exists:", os.path.exists(filename))

    if not os.path.exists(filename):

        return jsonify({
            "success": False,
            "message": f"File not found: {filename}"
        }), 404

    result = subprocess.run(
        ["python", filename],
        capture_output=True,
        text=True,
        cwd=BASE_DIR
    )

    status = "PASS"

    if result.returncode != 0:
        status = "FAIL"

    # Save execution log
    db.execution_logs.insert_one({

        "script_id": str(script["_id"]),
        "script_name": script["name"],
        "status": status,
        "output": result.stdout,
        "error": result.stderr,
        "executed_at": datetime.utcnow()

    })

    print("RETURN CODE:", result.returncode)
    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)

    return jsonify({
        "status": status,
        "output": result.stdout,
        "error": result.stderr
    })
# -----------------------------
# EXECUTION LOGS
# -----------------------------
@app.route('/logs')
def get_logs():

    logs = []

    for log in db.execution_logs.find().sort(
        "executed_at", -1
    ):

        logs.append({

            "script_name": log["script_name"],
            "status": log["status"],
            "output": log["output"],
            "error": log["error"],
            "executed_at": str(log["executed_at"])

        })

    return jsonify(logs)


# -----------------------------
# DASHBOARD STATS
# -----------------------------
@app.route('/stats')
def stats():

    total_scripts = db.scripts.count_documents({})

    passed = db.execution_logs.count_documents({
        "status": "PASS"
    })

    failed = db.execution_logs.count_documents({
        "status": "FAIL"
    })

    return jsonify({

        "total_scripts": total_scripts,
        "passed": passed,
        "failed": failed

    })

@app.route('/signup')
def signup():
    return render_template('signup.html')
@app.route('/register',methods=['POST'])
def register() :
    fullname =request.form.get("fullname")
    username=request.form.get("username")
    email=request.form.get("email")
    password=request.form.get("password")
    confirm_password=request.form.get("confirm_password")
    if password!=confirm_password:
        return "Sorry Password do not match"
    existing_user=db.users.find_one({
        "username" :username
    })
    if existing_user:
        return "This username already exists"
    hashed_password=bcrypt.hashpw(
        password.encode('utf-8'),
        bcrypt.gensalt()
    )
    db.users.insert_one (
        {
            "fullname":fullname,
            "username":username,
            "email":email,
            "password":hashed_password,
             "role":"user"
        }
    )
    return redirect('/')


