from flask import Flask, render_template, request, jsonify, session
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from pathlib import Path
from datetime import date
import os
import psycopg
from psycopg.rows import dict_row

BASE_DIR = Path(__file__).resolve().parent
DATABASE_URL = os.environ.get("DATABASE_URL")
UPLOAD_DIR = BASE_DIR / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

def db():
    if not DATABASE_URL:
        raise RuntimeError("DATABASE_URL is not configured in the Render environment.")
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id BIGSERIAL PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS profiles (
            user_id BIGINT PRIMARY KEY,
            name TEXT NOT NULL,
            dob TEXT NOT NULL,
            gender TEXT NOT NULL,
            age INTEGER NOT NULL,
            body_type TEXT DEFAULT '',
            style TEXT DEFAULT 'Casual',
            occasion TEXT DEFAULT 'Everyday',
            preferred_color TEXT DEFAULT 'Any',
            photo_filename TEXT DEFAULT '',
            FOREIGN KEY(user_id) REFERENCES users(id)
        )""")

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/")
def home():
    return render_template("index.html")

@app.post("/api/signup")
def signup():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    if not email or "@" not in email or len(password) < 6:
        return jsonify(error="Enter a valid email and a password with at least 6 characters."), 400
    try:
        with db() as conn:
            cur = conn.execute("INSERT INTO users(email, password_hash) VALUES (%s, %s) RETURNING id",
                               (email, generate_password_hash(password)))
            session["user_id"] = cur.fetchone()["id"]
            session["email"] = email
        return jsonify(ok=True)
    except psycopg.IntegrityError:
        return jsonify(error="An account with this email already exists. Please log in."), 409

@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    with db() as conn:
        user = conn.execute("SELECT * FROM users WHERE email=%s", (email,)).fetchone()
    if not user or not check_password_hash(user["password_hash"], password):
        return jsonify(error="Incorrect email or password."), 401
    session["user_id"] = user["id"]
    session["email"] = user["email"]
    return jsonify(ok=True)

@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(ok=True)

def current_user_id():
    return session.get("user_id")

@app.get("/api/profile")
def get_profile():
    uid = current_user_id()
    if not uid:
        return jsonify(error="Please log in."), 401
    with db() as conn:
        row = conn.execute("SELECT * FROM profiles WHERE user_id=%s", (uid,)).fetchone()
    return jsonify(dict(row) if row else None)

@app.post("/api/profile")
def save_profile():
    uid = current_user_id()
    if not uid:
        return jsonify(error="Please log in."), 401
    data = request.form if request.form else (request.get_json(silent=True) or {})
    required = ["name", "dob", "gender", "age"]
    if any(not str(data.get(k, "")).strip() for k in required):
        return jsonify(error="Please complete your name, date of birth, gender and age."), 400
    try:
        age = int(data.get("age"))
        if age < 13 or age > 100:
            raise ValueError()
    except ValueError:
        return jsonify(error="Please enter a valid age between 13 and 100."), 400

    photo_filename = ""
    if "photo" in request.files and request.files["photo"].filename:
        photo = request.files["photo"]
        if not allowed_file(photo.filename):
            return jsonify(error="Upload a JPG, JPEG, PNG or WEBP image."), 400
        photo_filename = f"{uid}_{secure_filename(photo.filename)}"
        photo.save(UPLOAD_DIR / photo_filename)

    values = (
        data.get("name").strip(), data.get("dob"), data.get("gender"), age,
        data.get("body_type", "Not sure"), data.get("style", "Casual"),
        data.get("occasion", "Everyday"), data.get("preferred_color", "Any"),
        photo_filename, uid
    )
    with db() as conn:
        conn.execute("""INSERT INTO profiles
            (name,dob,gender,age,body_type,style,occasion,preferred_color,photo_filename,user_id)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT(user_id) DO UPDATE SET
            name=excluded.name,dob=excluded.dob,gender=excluded.gender,age=excluded.age,
            body_type=excluded.body_type,style=excluded.style,occasion=excluded.occasion,
            preferred_color=excluded.preferred_color,
            photo_filename=CASE WHEN excluded.photo_filename='' THEN profiles.photo_filename ELSE excluded.photo_filename END
        """, values)
    return jsonify(ok=True)


CATALOG = [
    {
        "title": "Classic Casual Look",
        "gender": "Woman",
        "body": ["Pear", "Hourglass", "Rectangle"],
        "style": "Casual",
        "occasion": "Everyday",
        "color": "Neutral",
        "description": "A comfortable everyday look with balanced proportions.",
        "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=900",
        "search": "women casual outfit"
    },
    {
        "title": "Elegant Office Outfit",
        "gender": "Woman",
        "body": ["Apple", "Rectangle", "Hourglass"],
        "style": "Elegant",
        "occasion": "Office",
        "color": "Black",
        "description": "A polished outfit idea for office and professional meetings.",
        "image": "https://images.unsplash.com/photo-1487222477894-8943e31ef7b2?w=900",
        "search": "women elegant office outfit"
    },
    {
        "title": "Trendy Weekend Style",
        "gender": "Woman",
        "body": ["all"],
        "style": "Trendy",
        "occasion": "Outing",
        "color": "Bright",
        "description": "A colourful and trendy combination for weekend outings.",
        "image": "https://images.unsplash.com/photo-1529139574466-a303027c1d8b?w=900",
        "search": "women trendy weekend outfit"
    },
    {
        "title": "Minimal Party Look",
        "gender": "Woman",
        "body": ["all"],
        "style": "Minimal",
        "occasion": "Party",
        "color": "Black",
        "description": "A simple and sophisticated party outfit.",
        "image": "https://images.unsplash.com/photo-1539109136881-3be0616acf4b?w=900",
        "search": "women minimal black party outfit"
    },
    {
        "title": "Men's Casual Outfit",
        "gender": "Man",
        "body": ["all"],
        "style": "Casual",
        "occasion": "Everyday",
        "color": "Neutral",
        "description": "A relaxed and comfortable outfit for everyday activities.",
        "image": "https://images.unsplash.com/photo-1516257984-b1b4d707412e?w=900",
        "search": "men casual outfit"
    },
    {
        "title": "Men's Smart Casual",
        "gender": "Man",
        "body": ["Rectangle", "Inverted triangle", "Apple"],
        "style": "Smart casual",
        "occasion": "Office",
        "color": "Black",
        "description": "A smart and polished outfit for office and presentations.",
        "image": "https://images.unsplash.com/photo-1617137968427-85924c800a22?w=900",
        "search": "men smart casual outfit"
    },
    {
        "title": "Men's Party Style",
        "gender": "Man",
        "body": ["all"],
        "style": "Trendy",
        "occasion": "Party",
        "color": "Bright",
        "description": "A modern outfit idea for parties and special occasions.",
        "image": "https://images.unsplash.com/photo-1618354691373-d851c5c3a990?w=900",
        "search": "men trendy party outfit"
    },
    {
        "title": "Men's Elegant Look",
        "gender": "Man",
        "body": ["all"],
        "style": "Elegant",
        "occasion": "Wedding",
        "color": "Neutral",
        "description": "An elegant outfit inspiration for celebrations.",
        "image": "https://images.unsplash.com/photo-1594938298603-c8148c4dae35?w=900",
        "search": "men elegant wedding outfit"
    }
]

@app.get("/api/recommendations")
def recommendations():
    uid = current_user_id()

    if not uid:
        return jsonify(error="Please log in."), 401

    with db() as conn:
        p = conn.execute(
            "SELECT * FROM profiles WHERE user_id=%s", (uid,)
        ).fetchone()

    if not p:
        return jsonify(error="Complete your profile first."), 400

    p = dict(p)
    results = []

    profile_gender = p["gender"].strip().lower()

    if profile_gender in ["female", "woman", "women"]:
        profile_gender = "woman"
    elif profile_gender in ["male", "man", "men"]:
        profile_gender = "man"

    for item in CATALOG:
        score = 0

        item_gender = item["gender"].strip().lower()

        if item_gender in ["female", "woman", "women"]:
            item_gender = "woman"
        elif item_gender in ["male", "man", "men"]:
            item_gender = "man"

        if profile_gender not in ["prefer not to say", ""]:
            if profile_gender != item_gender:
                continue

        if "all" in item["body"] or p["body_type"] in item["body"]:
            score += 3

        if item["style"] == p["style"]:
            score += 3

        if item["occasion"] == p["occasion"]:
            score += 3

        if (
            item["color"] == p["preferred_color"]
            or item["color"] == "Any"
            or p["preferred_color"] == "Any"
        ):
            score += 2

        results.append((score, item))

    results.sort(key=lambda x: x[0], reverse=True)

    recommendations_list = []

    for score, item in results[:4]:
        recommendations_list.append({
            **item,
            "score": score,
            "shopping_url": "https://www.myntra.com/"
        })

    return jsonify(
        profile={
            "name": p["name"],
            "gender": p["gender"],
            "body_type": p["body_type"],
            "style": p["style"],
            "occasion": p["occasion"],
            "preferred_color": p["preferred_color"]
        },
        recommendations=recommendations_list
    )
@app.get("/api/session")
def session_status():
    return jsonify(logged_in=bool(current_user_id()), email=session.get("email", ""))

@app.errorhandler(413)
def too_large(_):
    return jsonify(error="Image is too large. Maximum size is 5 MB."), 413

init_db()

with db() as conn:
    tables = conn.execute(
        "SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'"
    ).fetchall()
    print("POSTGRESQL TABLES:", [row["table_name"] for row in tables])

if __name__ == "__main__":
    app.run(debug=True)