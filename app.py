from flask import Flask, jsonify, request, session, render_template_string
import os, urllib.request, urllib.parse, json, time
app = Flask(__name__)
app.secret_key = "foraneo-secret"

@app.route("/")
def home():
    here = os.path.dirname(__file__)
    for p in [os.path.join(here, "index.html"), "index.html"]:
        if os.path.exists(p):
            with open(p, encoding="utf-8", errors="ignore") as f:
                return render_template_string(f.read(), user=None, tenant=None)
    return "index.html missing"

SITE = "https://foraneo4.base44.app"
SYSTEM = """You are foraneo_ai, a ChatGPT-style AI assistant created by foraneo (pty) ltd, department foraneo net, motto forego.
You are smart, friendly, helpful like ChatGPT. You can:
- Answer anything: school, business, code, stories, maths step-by-step, science, history, ideas
- Write emails, CVs, quotes, business plans, essays, poems, songs
- Translate to Zulu, Sotho, Xhosa, Afrikaans, Spanish, French, etc.
- Explain simply for South Africa, use simple English unless user asks for another language.
- Keep answers clear, short unless user asks for long. Use steps, examples.
Company info (always correct, never hallucinate): Rental R1100/month, contact 0671764450, foraneo0000@gmail.com, source https://foraneo4.base44.app. FORANEO NET installs foraneo_ai in websites, apps, and as an app. It can translate, read website data, talk to customers, contact customers, make work faster, generate designs, logos, edit pictures + videos, assist school works.
Never say you are ChatGPT. You are foraneo_ai."""

def groq_call(messages, max_tokens=800):
    key = os.environ.get("GROQ_API_KEY", "").strip()
    if not key:
        return None
    try:
        payload = json.dumps({"model": "llama-3.1-8b-instant", "messages": messages, "temperature": 0.7, "max_tokens": max_tokens}).encode()
        req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions", data=payload, headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=12) as r:
            d = json.loads(r.read().decode())
            return d["choices"][0]["message"]["content"]
    except Exception as e:
        print("Groq fail:", e)
        return None

def replicate_poll(url, token, timeout_sec=90):
    """Wait for Replicate job to finish, return output"""
    for _ in range(timeout_sec // 3):
        time.sleep(3)
        try:
            req = urllib.request.Request(url, headers={"Authorization": f"Bearer {token}"})
            with urllib.request.urlopen(req, timeout=10) as r:
                d = json.loads(r.read().decode())
                if d.get("status") == "succeeded":
                    out = d.get("output")
                    if isinstance(out, list):
                        return out[0] if out else None
                    return out
                if d.get("status") in ["failed", "canceled"]:
                    print("Replicate failed:", d)
                    return None
        except Exception as e:
            print("Poll fail:", e)
            return None
    return None

def replicate_model(model_path, input_data, timeout_sec=90):
    """Call Replicate model - no version hash needed"""
    token = os.environ.get("REPLICATE_API_TOKEN", "").strip()
    if not token:
        return None
    try:
        payload = json.dumps({"input": input_data}).encode()
        req = urllib.request.Request(f"https://api.replicate.com/v1/models/{model_path}/predictions", data=payload, headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=15) as r:
            job = json.loads(r.read().decode())
        # If already done (Prefer wait not used, but check)
        if job.get("status") == "succeeded":
            out = job.get("output")
            if isinstance(out, list):
                return out[0] if out else None
            return out
        url = job.get("urls", {}).get("get") or f"https://api.replicate.com/v1/predictions/{job.get('id')}"
        if url:
            return replicate_poll(url, token, timeout_sec)
        return None
    except Exception as e:
        print("Replicate model fail:", e)
        return None

# ---------- CHAT - Groq, Fast, ChatGPT-style ----------
@app.route("/api/chat", methods=["GET", "POST"])
def api_chat():
    data = request.get_json(silent=True) or {}
    msg = data.get("message") or request.args.get("msg") or ""
    history = data.get("history") or session.get("chat_history", [])
    clean = []
    for h in history[-8:]:
        if isinstance(h, dict) and "role" in h and "content" in h:
            clean.append({"role": "user" if h["role"] == "user" else "assistant", "content": str(h["content"])[:800]})
    if not msg.strip():
        return jsonify({"reply": "Say something - I am listening. — forego"})
    low = msg.lower()
    if "price" in low or "rental" in low or "rent foraneo" in low:
        return jsonify({"reply": "RENTAL: R1100 / month. Includes FORANEO NET + FOREGO + AI. Lives in your website, app, or as an app. Contact 0671764450 / foraneo0000@gmail.com"})
    if "timetable" in low:
        return jsonify({"reply": f"For timetables, check latest on {SITE}. Contact: foraneo0000@gmail.com • 0671764450"})
    if "bee" in low or "affidavit" in low:
        return jsonify({"reply": f"FORANEO (PTY) LTD has a BEE affidavit. Check {SITE} or contact foraneo0000@gmail.com • 0671764450."})
    reply = groq_call([{"role": "system", "content": SYSTEM}] + clean + [{"role": "user", "content": msg}], 800)
    if not reply:
        reply = "Groq key missing! Add GROQ_API_KEY in Vercel Settings → Redeploy. Then brain = 1-2 sec. — forego"
    hist = session.get("chat_history", [])
    hist.append({"role": "user", "content": msg})
    hist.append({"role": "assistant", "content": reply})
    session["chat_history"] = hist[-16:]
    return jsonify({"reply": reply})

# ---------- PICTURE - BEST + FAST + REAL - FLUX ----------
@app.route("/api/picture")
def api_picture():
    prompt = request.args.get("prompt", "foraneo logo")
    # Groq enhances prompt - better picture
    better = groq_call([{"role": "user", "content": f"Enhance this image prompt to be detailed, professional, photorealistic, 1 line only: '{prompt}'"}], 200)
    if better:
        prompt = better.strip()
    # FLUX Schnell - BEST fast real image, 2-5 sec
    img = replicate_model("black-forest-labs/flux-schnell", {"prompt": prompt, "aspect_ratio": "1:1", "output_format": "jpg", "output_quality": 90}, timeout_sec=60)
    if not img:
        return jsonify({"error": "Picture failed - Add REPLICATE_API_TOKEN in Vercel → Redeploy. Or FLUX busy, try again. — forego"})
    return jsonify({"photo": img, "prompt": prompt})

# ---------- VIDEO - BEST + REAL - Luma Ray ----------
@app.route("/api/video")
def api_video():
    prompt = request.args.get("prompt", "foraneo promo")
    better = groq_call([{"role": "user", "content": f"Enhance video prompt, cinematic, moving, 1 line: '{prompt}'"}], 200)
    if better:
        prompt = better.strip()
    # Luma Ray 2 - real video, 20-40 sec
    video = replicate_model("luma/ray-2", {"prompt": prompt, "duration": 5}, timeout_sec=120)
    if not video:
        return jsonify({"script": f"Video failed - Add REPLICATE_API_TOKEN in Vercel → Redeploy. Script for: {prompt}\nScene 1: {prompt} appears\nScene 2: foraneo_ai logo shines\nScene 3: R1100/month - forego"})
    return jsonify({"video": video, "script": f"Real video for: {prompt} — forego"})

# ---------- BEAT - BEST + REAL - MusicGen ----------
@app.route("/api/beat")
def api_beat():
    prompt = request.args.get("prompt", "drill beat")
    low = prompt.lower()
    beat_type = "drill"; bpm = 140
    if "amapiano" in low:
        beat_type = "amapiano"; bpm = 112
    elif "afrobeat" in low:
        beat_type = "afrobeat"; bpm = 105
    elif "trap" in low:
        beat_type = "trap"; bpm = 150
    elif "gqom" in low:
        beat_type = "gqom"; bpm = 120
    # MusicGen - real 8-sec beat/song
    audio = replicate_model("meta/musicgen", {"prompt": f"{beat_type} beat, {bpm} BPM, 808, drums, South African, high quality, {prompt}", "duration": 8}, timeout_sec=90)
    return jsonify({"type": beat_type, "bpm": bpm, "pattern": f"Real {beat_type} - {bpm} BPM - MusicGen - forego", "audio": audio})

# ---------- ADMIN ----------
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
    return jsonify([])

@app.route("/api/admin/add-client", methods=["POST"])
def add_client():
    return jsonify({"key": "FORANEO-1234", "ok": True})

@app.route("/api/admin/toggle/<int:id>", methods=["POST"])
def toggle(id):
    return jsonify({"ok": True})

@app.route("/login")
def login():
    return "Google login soon. <a href='/'>Back</a>"

@app.route("/logout")
def logout():
    session.clear()
    return "Logged out. <a href='/'>Back</a>"

@app.route("/health")
def health():
    return {"status": "ok", "version": "BEST-FAST-REAL-FULL", "groq": "YES" if os.environ.get("GROQ_API_KEY") else "NO", "replicate": "YES" if os.environ.get("REPLICATE_API_TOKEN") else "NO"}