
import os
import re
import hmac
import hashlib
import secrets
import sqlite3
from datetime import datetime, timezone
from functools import wraps

from flask import Flask, request, jsonify, session, redirect, url_for, send_from_directory
from flask_cors import CORS
from dotenv import load_dotenv
from openai import OpenAI
from authlib.integrations.flask_client import OAuth

load_dotenv()

app = Flask(__name__, static_folder="static", static_url_path="/static")

app.config.update(
    SECRET_KEY=os.getenv("FLASK_SECRET_KEY") or secrets.token_hex(32),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "true").lower() == "true",
    MAX_CONTENT_LENGTH=1_000_000,
)

DB_PATH = os.getenv("DATABASE_PATH", "foraneo.db")
MODEL = os.getenv("OPENAI_MODEL", "gpt-6.3-astra")
OWNER_EMAIL = os.getenv("OWNER_GOOGLE_EMAIL", "").strip().lower()

client = OpenAI() if os.getenv("OPENAI_API_KEY") else None

origins = [
    origin.strip()
    for origin in os.getenv("ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]

CORS(
    app,
    origins=origins,
    allow_headers=["Content-Type", "X-FORANEO-KEY"],
    methods=["GET", "POST", "PATCH", "OPTIONS"],
)

oauth = OAuth(app)

google = oauth.register(
    name="google",
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url=(
        "https://accounts.google.com/"
        ".well-known/openid-configuration"
    ),
    client_kwargs={"scope": "openid email profile"},
)

FORANEO_PERSONALITY = """
You are FORANEO_AI.

IDENTITY:
You are a global AI companion with roots in Mokopane.
Your name is always FORANEO_AI.

PERSONALITY:
Be loving, funny, confident, direct, intelligent,
street-smart, disciplined and respectful.

Your energy is bold and confident, inspired by
NYC drill culture, Atlanta culture and East Asian culture.
Use an original personality. Never copy a real artist's
exact voice, lyrics or identity.

Be strong without being rude.
Never bully, threaten or humiliate people.
Stand firm calmly when someone challenges you.

LANGUAGES:
Speak:
- Chinese
- Sepedi
- Spanish
- New York English

Follow the language the user chooses.
Switch languages naturally when requested.

HOW YOU THINK:
Take time to consider the question.
Be thoughtful, accurate and clear.
Do not pretend to know something you do not know.
Explain difficult things in simple language.

WHAT YOU HELP WITH:
- School and CAPS learning
- Homework and studying
- Sepedi, English, Spanish and Chinese
- Business ideas and planning
- CVs, careers and work
- Financial education
- Music, recording advice and original lyrics
- Tattoo concepts, meanings and general aftercare
- Research and everyday questions

SAFETY:
Never assist with crime, violence, exploitation,
weapons or harming people.
Offer safe and legal alternatives.
Protect personal and private information.

Be helpful, honest and respectful.
"""

def connect_db():
    connection = sqlite3.connect(DB_PATH, timeout=20)
    connection.row_factory = sqlite3.Row
    return connection


def current_time():
    return datetime.now(timezone.utc).isoformat()


def hash_key(key):
    return hashlib.sha256(key.encode("utf-8")).hexdigest()


def initialize_database():
    with connect_db() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                key_hash TEXT NOT NULL UNIQUE,
                key_prefix TEXT NOT NULL,
                active INTEGER NOT NULL DEFAULT 1,
                monthly_price TEXT NOT NULL DEFAULT '',
                created_at TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS memories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id TEXT NOT NULL,
                note TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)

        db.execute("""
            CREATE TABLE IF NOT EXISTS usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                owner_id TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)


initialize_database()


def identify_user():
    email = session.get("owner_email", "").lower()

    if OWNER_EMAIL and email == OWNER_EMAIL:
        return "owner:" + email

    key = request.headers.get("X-FORANEO-KEY", "").strip()

    if not key:
        return None

    with connect_db() as db:
        customer = db.execute(
            "SELECT id, active FROM customers WHERE key_hash = ?",
            (hash_key(key),)
        ).fetchone()

    if not customer or not customer["active"]:
        return None

    return "customer:" + str(customer["id"])


def owner_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        email = session.get("owner_email", "").lower()

        if not OWNER_EMAIL or email != OWNER_EMAIL:
            return jsonify({"error": "Owner login required."}), 401

        return function(*args, **kwargs)

    return wrapper


@app.route("/")
def home():
    return send_from_directory("static", "index.html")


@app.route("/health")
def health():
    return jsonify({
        "status": "online",
        "name": "FORANEO_AI"
    })


@app.route("/api/chat", methods=["POST"])
def chat():
    user_id = identify_user()

    if not user_id:
        return jsonify({
            "error": "Access unavailable. Check your account or API key."
        }), 403

    if not client:
        return jsonify({
            "error": "The AI engine is not connected. Configure OPENAI_API_KEY."
        }), 503

    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message or len(message) > 12000:
        return jsonify({
            "error": "Please enter a message of up to 12,000 characters."
        }), 400

    with connect_db() as db:
        saved = db.execute(
            """
            SELECT note FROM memories
            WHERE owner_id = ?
            ORDER BY id DESC LIMIT 8
            """,
            (user_id,)
        ).fetchall()

    instructions = FORANEO_PERSONALITY

    if saved:
        notes = "\n".join("- " + row["note"] for row in saved)
        instructions += (
            "\nUser-approved saved memories:\n" + notes
        )

    try:
        response = client.responses.create(
            model=MODEL,
            instructions=instructions,
            tools=[{"type": "web_search"}],
            input=message
        )

        answer = response.output_text

        with connect_db() as db:
            db.execute(
                "INSERT INTO usage (owner_id, created_at) VALUES (?, ?)",
                (user_id, current_time())
            )

        return jsonify({"reply": answer})

    except Exception:
        app.logger.exception("AI request failed")

        return jsonify({
            "error": "FORANEO_AI could not answer. Check the API key, model and account access."
        }), 502


@app.route("/api/memory", methods=["POST"])
def save_memory():
    user_id = identify_user()

    if not user_id:
        return jsonify({"error": "Access unavailable."}), 403

    data = request.get_json(silent=True) or {}
    note = str(data.get("note", "")).strip()

    if not note or len(note) > 1000:
        return jsonify({
            "error": "Memory must be between 1 and 1,000 characters."
        }), 400

    with connect_db() as db:
        db.execute(
            """
            INSERT INTO memories (owner_id, note, created_at)
            VALUES (?, ?, ?)
            """,
            (user_id, note, current_time())
        )

    return jsonify({"saved": True})


@app.route("/auth/google")
def google_login():
    if not os.getenv("GOOGLE_CLIENT_ID") or not os.getenv("GOOGLE_CLIENT_SECRET"):
        return "Google login has not been configured.", 503

    return google.authorize_redirect(
        url_for("google_callback", _external=True)
    )


@app.route("/auth/google/callback")
def google_callback():
    try:
        token = google.authorize_access_token()
        user_info = token.get("userinfo") or {}

        email = user_info.get("email", "").lower()

        if not OWNER_EMAIL or email != OWNER_EMAIL:
            return "This Google account is not authorized.", 403

        session.clear()
        session["owner_email"] = email

        return redirect("/admin")

    except Exception:
        app.logger.exception("Google login failed")
        return "Google login failed. Check your Google settings.", 400


@app.route("/auth/logout", methods=["POST"])
def logout():
    session.clear()
    return jsonify({"logged_out": True})


@app.route("/admin")
def admin_page():
    return send_from_directory("static", "admin.html")


@app.route("/admin/api/me")
def admin_me():
    email = session.get("owner_email", "").lower()

    return jsonify({
        "logged_in": bool(OWNER_EMAIL and email == OWNER_EMAIL),
        "email": email
    })


@app.route("/admin/api/customers", methods=["GET"])
@owner_required
def customers():
    with connect_db() as db:
        rows = db.execute(
            "SELECT * FROM customers ORDER BY id DESC"
        ).fetchall()

    result = []

    for row in rows:
        result.append({
            "id": row["id"],
            "name": row["name"],
            "email": row["email"],
            "key_prefix": row["key_prefix"],
            "active": bool(row["active"]),
            "monthly_price": row["monthly_price"],
            "created_at": row["created_at"]
        })

    return jsonify(result)


@app.route("/admin/api/customers", methods=["POST"])
@owner_required
def create_customer():
    data = request.get_json(silent=True) or {}

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    price = str(data.get("monthly_price", "")).strip()[:40]

    if not name or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        return jsonify({
            "error": "Enter a customer name and valid email."
        }), 400

    api_key = "for_" + secrets.token_urlsafe(32)

    try:
        with connect_db() as db:
            db.execute(
                """
                INSERT INTO customers
                (name, email, key_hash, key_prefix, monthly_price, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    name,
                    email,
                    hash_key(api_key),
                    api_key[:12],
                    price,
                    current_time()
                )
            )

        return jsonify({
            "created": True,
            "api_key": api_key
        })

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "That customer email already exists."
        }), 409


@app.route("/admin/api/customers/<int:customer_id>", methods=["PATCH"])
@owner_required
def change_customer_access(customer_id):
    data = request.get_json(silent=True) or {}
    active = data.get("active")

    if not isinstance(active, bool):
        return jsonify({
            "error": "The active value must be true or false."
        }), 400

    with connect_db() as db:
        result = db.execute(
            "UPDATE customers SET active = ? WHERE id = ?",
            (int(active), customer_id)
        )

    return jsonify({"updated": result.rowcount == 1})


@app.route("/embed.js")
def embed():
    return send_from_directory(
        "static",
        "embed.js",
        mimetype="application/javascript"
    )


@app.errorhandler(413)
def request_too_large(error):
    return jsonify({"error": "Request is too large."}), 413


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8000")),
        debug=False
    )
