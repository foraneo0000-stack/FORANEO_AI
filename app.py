from flask import Flask, jsonify, request, session, render_template_string
import os
app = Flask(__name__)
app.secret_key = "foraneo-secret"

# --- Fix lowercase JS -> correct JS, without changing your details ---
FIXES = [
    ("localstorage", "localStorage"),
    ("getelementbyid", "getElementById"),
    ("queryselector", "querySelector"),
    ("createelement", "createElement"),
    ("appendchild", "appendChild"),
    ("getitem", "getItem"),
    ("setitem", "setItem"),
    ("removeitem", "removeItem"),
    ("json.parse", "JSON.parse"),
    ("json.stringify", "JSON.stringify"),
    ("math.floor", "Math.floor"),
    ("math.random", "Math.random"),
    ("date.now", "Date.now"),
    ("new date()", "new Date()"),
    ("encodeuricomponent", "encodeURIComponent"),
    ("new filereader", "new FileReader"),
    ("readasdataurl", "readAsDataURL"),
    ("readastext", "readAsText"),
    ("tolowercase", "toLowerCase"),
    ("touppercase", "toUpperCase"),
    ("indexof", "indexOf"),
    ("tolocaletimestring", "toLocaleTimeString"),
    ("getusermedia", "getUserMedia"),
    ("srcobject", "srcObject"),
    ("gettracks", "getTracks"),
    ("innerhtml", "innerHTML"),
    ("innertext", "innerText"),
    ("textcontent", "textContent"),
    ("classname", "className"),
    ("bordercolor", "borderColor"),
    ("fontsize", "fontSize"),
    ("margintop", "marginTop"),
    ("textalign", "textAlign"),
    ("foreach", "forEach"),
    ("findindex", "findIndex"),
    ("urlsearchparams", "URLSearchParams"),
    ("clipboard.writetext", "clipboard.writeText"),
    ("settimeout", "setTimeout"),
    ("speechsynthesisutterance", "SpeechSynthesisUtterance"),
    ("speechsynthesis", "speechSynthesis"),
    ("speechrecognition", "SpeechRecognition"),
    ("webkitspeechrecognition", "webkitSpeechRecognition"),
    ("tone.start", "Tone.start"),
    ("tone.transport", "Tone.Transport"),
    ("tone.membranesynth", "Tone.MembraneSynth"),
    ("tone.noisesynth", "Tone.NoiseSynth"),
    ("tone.metalsynth", "Tone.MetalSynth"),
    ("tone.synth", "Tone.Synth"),
    ("tone.loop", "Tone.Loop"),
    ("triggerattackrelease", "triggerAttackRelease"),
    ("todestination", "toDestination"),
    ("pitchdecay", "pitchDecay"),
]

@app.route("/")
def home():
    here = os.path.dirname(__file__)
    for path in [os.path.join(here, "index.html"),
                 os.path.join(here, "..", "index.html"),
                 "index.html"]:
        if os.path.exists(path):
            with open(path, encoding="utf-8", errors="ignore") as f:
                html = f.read()
            # Fix casing - keep all your details, just fix JS names
            for old, new in FIXES:
                html = html.replace(old, new)
            # Fix Tone.Transport capital T in .bpm etc is already ok
            # Fix localStorage.getItem etc after first pass
            html = html.replace("localStorage.getitem", "localStorage.getItem")
            html = html.replace("localStorage.setitem", "localStorage.setItem")
            return render_template_string(html, user=None, tenant=None)
    return "index.html missing"

@app.route("/api/chat", methods=["GET", "POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    msg = (data.get("message") or request.args.get("msg") or request.args.get("message") or "").lower()
    orig = data.get("message") or request.args.get("msg") or ""
    if "price" in msg or "rental" in msg or "rent" in msg or "1100" in msg:
        reply = "RENTAL: R1100 / month. Includes FORANEO NET + FOREGO + AI. Contact 0671764450 / foraneo0000@gmail.com"
    elif "timetable" in msg:
        reply = "For timetables, check latest on https://foraneo4.base44.app - foraneo updates timetables there. Contact: foraneo0000@gmail.com - 0671764450"
    elif "bee" in msg or "affidavit" in msg:
        reply = "FORANEO (PTY) LTD has a BEE affidavit. For latest document, check https://foraneo4.base44.app or contact foraneo0000@gmail.com - 0671764450"
    elif "department" in msg:
        reply = "FORANEO (PTY) LTD has four departments. One is FORANEO NET - installs FORANEO_AI in websites, apps, and as an app. For full list, check https://foraneo4.base44.app"
    elif "foraneo" in msg or "company" in msg or "who are you" in msg:
        reply = "FORANEO (PTY) LTD - Department: FORANEO NET - AI: FORANEO_AI - Motto: FOREGO - Owner: foraneo0000@gmail.com - 0671764450 - Source: https://foraneo4.base44.app. FORANEO NET: we install FORANEO_AI in websites, apps, and as an app. It can translate, read website data, talk to customers, contact customers, make work faster, generate designs, logos, edit pictures + videos, assist school works. Rental: R1100/month."
    elif "service" in msg:
        reply = "Services: FORANEO NET, FOREGO, AI Assistant, translate, designs + logos, edit pictures + videos, school work. All in R1100/month."
    elif "contact" in msg:
        reply = "Contact FORANEO: 0671764450 | foraneo0000@gmail.com | FORANEO (PTY) LTD"
    elif "hello" in msg or "hi" in msg or "yo" in msg:
        reply = "Hello! I am FORANEO_AI, live and working. Ask me about Price, Services, Company, or Contact. Motto: FOREGO."
    else:
        reply = "I hear you: " + orig + ". I am FORANEO_AI - ask me about Price, Services, Company, or Contact. Motto: FOREGO."
    return jsonify({"reply": reply})

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    d = request.get_json(silent=True) or {}
    if d.get("email") == "foraneo0000@gmail.com" and d.get("phone") == "0671764450":
        session["admin"] = True
        return jsonify({"ok": True})
    return jsonify({"error": "wrong"}), 401

@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.clear()
    return jsonify({"ok": True})

@app.route("/api/admin/clients")
def clients():
    if not session.get("admin"):
        return jsonify({"error": "login"}), 401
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
    return {"status": "ok", "version": "FIXED-CASING"}