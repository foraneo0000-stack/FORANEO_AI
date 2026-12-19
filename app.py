from flask import Flask, jsonify, request, session, render_template_string
import os, re, urllib.request, urllib.parse, json
app = Flask(__name__)
app.secret_key = "foraneo-secret"

@app.route("/")
def home():
    here = os.path.dirname(__file__)
    for p in [os.path.join(here,"index.html"), "index.html"]:
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                return render_template_string(f.read(), user=None, tenant=None)
    return "index.html missing"

SITE="https://foraneo4.base44.app"
SYSTEM = """You are foraneo_ai, a ChatGPT-style AI assistant created by foraneo (pty) ltd, department foraneo net, motto forego.
You are smart, friendly, helpful, like ChatGPT. You can:
- Answer anything: school, business, code, stories, maths step-by-step, science, history, health info, ideas
- Write emails, CVs, quotes, business plans, essays, poems, songs
- Translate to Zulu, Sotho, Xhosa, Afrikaans, Spanish, French, etc.
- Explain simply for South Africa, use simple English unless user asks for another language.
- Keep answers clear, short unless user asks for long. Use steps, examples.
Company info (always correct, never hallucinate): Rental R1100/month, contact 0671764450, foraneo0000@gmail.com, source https://foraneo4.base44.app. FORANEO NET installs foraneo_ai in websites, apps, and as an app. It can translate, read website data, talk to customers, contact customers, make work faster, generate designs, logos, edit pictures + videos, assist school works.
Never say you are ChatGPT. You are foraneo_ai.
"""

def call_llm(user_msg, history):
    # 1) Groq - BEST, free, if you add GROQ_API_KEY in Vercel
    groq = os.environ.get("GROQ_API_KEY","")
    if groq:
        try:
            msgs = [{"role":"system","content":SYSTEM}] + history[-10:] + [{"role":"user","content":user_msg}]
            payload = json.dumps({"model":"llama-3.1-8b-instant","messages":msgs,"temperature":0.7,"max_tokens":1000}).encode()
            req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=payload, headers={"Authorization":f"Bearer {groq}","Content-Type":"application/json"})
            with urllib.request.urlopen(req, timeout=20) as r:
                d=json.loads(r.read().decode())
                return d["choices"][0]["message"]["content"]
        except Exception as e:
            print("Groq fail", e)
    # 2) Pollinations - FREE, no key, ChatGPT-like
    try:
        convo = SYSTEM + "\n\n"
        for m in history[-8:]:
            convo += f"{m['role']}: {m['content']}\n"
        convo += f"User: {user_msg}\nforaneo_ai:"
        url = "https://text.pollinations.ai/" + urllib.parse.quote(convo)
        req = urllib.request.Request(url, headers={"User-Agent":"foraneo_ai"})
        with urllib.request.urlopen(req, timeout=20) as r:
            txt = r.read().decode("utf-8", errors="ignore").strip()
            if len(txt)>5:
                return txt[:2500]
    except Exception as e:
        print("Pollinations fail", e)
    return None

@app.route("/api/chat", methods=["GET","POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    msg = data.get("message") or request.args.get("msg") or ""
    history = data.get("history") or session.get("chat_history", [])
    # Clean history to OpenAI format
    clean_hist = []
    for h in history[-10:]:
        if isinstance(h, dict) and "role" in h and "content" in h:
            clean_hist.append({"role": "user" if h["role"]=="user" else "assistant", "content": str(h["content"])[:1000]})
    if not msg.strip():
        return jsonify({"reply":"Say something - I am listening. — forego"})
    low = msg.lower()
    # Foraneo fast answers - never let LLM get price wrong
    if "price" in low or "rental" in low or "rent foraneo" in low:
        return jsonify({"reply":"RENTAL: R1100 / month. Includes FORANEO NET + FOREGO + AI. Lives in your website, app, or as an app. Contact 0671764450 / foraneo0000@gmail.com"})
    if "timetable" in low:
        return jsonify({"reply":f"For timetables, check latest on {SITE} - foraneo updates timetables there. Contact: foraneo0000@gmail.com • 0671764450"})
    if "bee" in low or "affidavit" in low:
        return jsonify({"reply":f"FORANEO (PTY) LTD has a BEE affidavit. For latest document, check {SITE} or contact foraneo0000@gmail.com • 0671764450."})
    # Real LLM for everything else
    reply = call_llm(msg, clean_hist)
    if not reply:
        reply = "My brain is loading - try again in 10 seconds. — forego. Or try: 'Write a story about Soweto' or 'Explain photosynthesis'"
    # Save memory
    hist = session.get("chat_history", [])
    hist.append({"role":"user","content":msg}); hist.append({"role":"assistant","content":reply})
    session["chat_history"] = hist[-20:]
    return jsonify({"reply": reply})

@app.route("/api/admin/login", methods=["POST"])
def admin_login():
    d=request.get_json(silent=True) or {}
    if d.get("email")=="foraneo0000@gmail.com" and d.get("phone")=="0671764450":
        session["admin"]=True; return jsonify({"ok":True})
    return jsonify({"error":"wrong"}),401
@app.route("/api/admin/logout", methods=["POST"])
def admin_logout():
    session.clear(); return jsonify({"ok":True})
@app.route("/api/admin/clients")
def clients(): return jsonify([])
@app.route("/api/admin/add-client", methods=["POST"])
def add_client(): return jsonify({"key":"FORANEO-1234","ok":True})
@app.route("/api/admin/toggle/<int:id>", methods=["POST"])
def toggle(id): return jsonify({"ok":True})
@app.route("/login")
def login(): return "Google login soon - use chat below. <a href='/'>Back</a>"
@app.route("/logout")
def logout():
    session.clear(); return "Logged out. <a href='/'>Back</a>"
@app.route("/health")
def health(): return {"status":"ok","version":"CHATGPT-CLONE"}