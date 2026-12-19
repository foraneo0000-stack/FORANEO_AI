from flask import Flask, jsonify, request, send_file, session
import os
app = Flask(__name__)
app.secret_key = "foraneo-secret"

@app.route("/")
def home():
    # serve your real index.html
    if os.path.exists("index.html"):
        return send_file("index.html")
    return "index.html missing - recreate it"

@app.route("/api/chat", methods=["POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("message") or "").lower()
    if "price" in msg or "rental" in msg or "1100" in msg:
        reply = "RENTAL: R1100 / month. Includes FORANEO NET + FOREGO + AI. Contact 0671764450 / foraneo0000@gmail.com"
    elif "foraneo" in msg or "company" in msg:
        reply = "FORANEO (PTY) LTD - Department: FORANEO NET - AI: FORANEO_AI - Motto: FOREGO - Owner: foraneo0000@gmail.com - 0671764450 - Source: https://foraneo4.base44.app"
    elif "service" in msg:
        reply = "Services: FORANEO NET, FOREGO, AI Assistant, translate, designs, logos, edit pictures + videos, school work."
    elif "contact" in msg:
        reply = "Contact FORANEO: 0671764450 | foraneo0000@gmail.com"
    elif "hello" in msg or "hi" in msg:
        reply = "Hello! I am FORANEO_AI. I am here, focused. What do you need? School, language, business, music?"
    else:
        reply = f"I hear you: {data.get('message','')}. I am FORANEO_AI - ask me about Price, Services, Company, or Contact. Motto: FOREGO."
    return jsonify({"reply": reply})

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    d = request.get_json(silent=True) or {}
    # check in app.py - never in index.html
    if d.get("email")=="foraneo0000@gmail.com" and d.get("phone")=="0671764450":
        session["admin"]=True
        return jsonify({"ok": True})
    return jsonify({"error":"wrong"}), 401

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return jsonify({"ok": True})

@app.route("/api/admin/clients")
def clients():
    if not session.get("admin"):
        return jsonify({"error":"login"}), 401
    return jsonify([])

@app.route("/api/admin/add-client", methods=["POST"])
def add_client():
    return jsonify({"key": "FORANEO-1234", "ok": True})

@app.route("/api/admin/toggle/<int:id>", methods=["POST"])
def toggle(id):
    return jsonify({"ok": True})

@app.route("/login")
def login():
    return "Google login coming soon - use Email login in the app for now. <a href='/'>Back</a>"

@app.route("/logout")
def logout():
    session.clear()
    return "Logged out. <a href='/'>Back</a>"

@app.route("/health")
def health():
    return {"status":"ok"}