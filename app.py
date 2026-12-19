from flask import Flask, jsonify, request, session, render_template_string
import os, re, urllib.request, urllib.parse, json
app = Flask(__name__)
app.secret_key = "foraneo-secret"

# --- Keep your FULL casing fix from before (same list) ---
FIXES = [
    ("localstorage", "localStorage"),("getelementbyid", "getElementById"),
    ("queryselector", "querySelector"),("createelement", "createElement"),
    ("appendchild", "appendChild"),("getitem", "getItem"),("setitem", "setItem"),
    ("removeitem", "removeItem"),("json.parse", "JSON.parse"),("json.stringify", "JSON.stringify"),
    ("math.floor", "Math.floor"),("math.random", "Math.random"),("date.now", "Date.now"),
    ("new date()", "new Date()"),("encodeuricomponent", "encodeURIComponent"),
    ("new filereader", "new FileReader"),("readasdataurl", "readAsDataURL"),
    ("readastext", "readAsText"),("tolowercase", "toLowerCase"),("touppercase", "toUpperCase"),
    ("indexof", "indexOf"),("startswith", "startsWith"),("endswith", "endsWith"),
    ("stoppropagation", "stopPropagation"),
    ("tolocaletimestring", "toLocaleTimeString"),
    ("getusermedia", "getUserMedia"),("srcobject", "srcObject"),("gettracks", "getTracks"),
    ("innerhtml", "innerHTML"),("innertext", "innerText"),("textcontent", "textContent"),
    ("classname", "className"),("bordercolor", "borderColor"),
    ("fontsize", "fontSize"),("margintop", "marginTop"),("textalign", "textAlign"),
    ("foreach", "forEach"),("findindex", "findIndex"),
    ("urlsearchparams", "URLSearchParams"),
    ("clipboard.writetext", "clipboard.writeText"),("settimeout", "setTimeout"),
    ("speechsynthesisutterance", "SpeechSynthesisUtterance"),
    ("speechsynthesis", "speechSynthesis"),("speechrecognition", "SpeechRecognition"),
    ("webkitspeechrecognition", "webkitSpeechRecognition"),
    ("tone.start", "Tone.start"),("tone.transport", "Tone.Transport"),
    ("tone.membranesynth", "Tone.MembraneSynth"),("tone.noisesynth", "Tone.NoiseSynth"),
    ("tone.metalsynth", "Tone.MetalSynth"),("tone.synth", "Tone.Synth"),("tone.loop", "Tone.Loop"),
    ("triggerattackrelease", "triggerAttackRelease"),
    ("todestination", "toDestination"),("pitchdecay", "pitchDecay"),
    ("onclick=\"newchat()", "onclick=\"newChat()"),("onclick=\"quickaction(", "onclick=\"quickAction("),
    ("onclick=\"openvideocall()", "onclick=\"openVideoCall()"),("onclick=\"installapp()", "onclick=\"installApp()"),
    ("onclick=\"openembedmodal()", "onclick=\"openEmbedModal()"),("onclick=\"openadmin()", "onclick=\"openAdmin()"),
    ("onclick=\"clearallchats()", "onclick=\"clearAllChats()"),("onclick=\"togglesidebar()", "onclick=\"toggleSidebar()"),
    ("onclick=\"setlang(", "onclick=\"setLang("),("onclick=\"setmode(", "onclick=\"setMode("),
    ("onclick=\"openbusiness()", "onclick=\"openBusiness()"),("onclick=\"savesitedata()", "onclick=\"saveSiteData()"),
    ("onclick=\"loginemail()", "onclick=\"loginEmail()"),("onclick=\"sendmsg()", "onclick=\"sendMsg()"),
    ("onclick=\"startvoice()", "onclick=\"startVoice()"),("onclick=\"showvideomaker()", "onclick=\"showVideoMaker()"),
    ("onclick=\"showhelp()", "onclick=\"showHelp()"),("onclick=\"adminlogin()", "onclick=\"adminLogin()"),
    ("onclick=\"adminlogout()", "onclick=\"adminLogout()"),("onclick=\"addclient()", "onclick=\"addClient()"),
    ("onclick=\"copyembed()", "onclick=\"copyEmbed()"),("onclick=\"copygeneralembed()", "onclick=\"copyGeneralEmbed()"),
    ("onclick=\"closeadmin()", "onclick=\"closeAdmin()"),("onclick=\"closeembedmodal()", "onclick=\"closeEmbedModal()"),
    ("onclick=\"savebusiness()", "onclick=\"saveBusiness()"),("onclick=\"closebusiness()", "onclick=\"closeBusiness()"),
    ("onclick=\"togglevideomic()", "onclick=\"toggleVideoMic()"),("onclick=\"testvideovoice()", "onclick=\"testVideoVoice()"),
    ("onclick=\"closevideocall()", "onclick=\"closeVideoCall()"),("onclick=\"sendvideotext()", "onclick=\"sendVideoText()"),
    ("onchange=\"handlefile(", "onchange=\"handleFile("),
    ("onkeydown=\"if(event.key==='enter') sendmsg()", "onkeydown=\"if(event.key==='Enter') sendMsg()"),
    ("onkeydown=\"if(event.key==='enter') sendvideotext()", "onkeydown=\"if(event.key==='Enter') sendVideoText()"),
]

@app.route("/")
def home():
    here = os.path.dirname(__file__)
    for path in [os.path.join(here, "index.html"), os.path.join(here, "..", "index.html"), "index.html"]:
        if os.path.exists(path):
            with open(path, encoding="utf-8", errors="ignore") as f:
                html = f.read()
            for old, new in FIXES:
                html = html.replace(old, new)
            return render_template_string(html, user=None, tenant=None)
    return "index.html missing"

SITE="https://foraneo4.base44.app"; EMAIL="foraneo0000@gmail.com"; PHONE="0671764450"

# ---------- REAL LLM - LIKE CHATGPT ----------
def call_llm(user_msg, history):
    """Free LLM via Pollinations - no key needed. Talks like ChatGPT."""
    system = (
        "You are foraneo_ai, created by foraneo (pty) ltd, department foraneo net, motto forego. "
        "You are helpful, friendly, smart like ChatGPT, speak simply for South Africa. "
        "You can help with school (all grades), business, emails, CVs, quotes, maths step-by-step, "
        "translate to Zulu, Sotho, Xhosa, Afrikaans, etc. "
        "Company info: Rental R1100/month, contact 0671764450, foraneo0000@gmail.com, source https://foraneo4.base44.app. "
        "If asked about foraneo company, always give that info. "
        "Keep answers short, clear, use simple English unless user asks for another language. "
        "Never say you are ChatGPT. You are foraneo_ai."
    )
    # Build conversation for context (last 6 messages)
    convo = system + "\n\n"
    for m in history[-6:]:
        convo += f"{m['role']}: {m['content']}\n"
    convo += f"User: {user_msg}\nforaneo_ai:"

    # Try 1: Pollinations Text (free, no key)
    try:
        url = "https://text.pollinations.ai/" + urllib.parse.quote(convo)
        req = urllib.request.Request(url, headers={"User-Agent": "foraneo_ai"})
        with urllib.request.urlopen(req, timeout=15) as r:
            txt = r.read().decode("utf-8", errors="ignore").strip()
            if txt and len(txt) > 5:
                return txt[:2000]
    except Exception as e:
        print("Pollinations failed:", e)

    # Try 2: Groq - if you add GROQ_API_KEY in Vercel later, it will use this (faster + smarter)
    groq_key = os.environ.get("GROQ_API_KEY", "")
    if groq_key:
        try:
            payload = json.dumps({
                "model": "llama-3.1-8b-instant",
                "messages": [{"role": "system", "content": system}] + history[-6:] + [{"role": "user", "content": user_msg}],
                "temperature": 0.7, "max_tokens": 800
            }).encode()
            req = urllib.request.Request("https://api.groq.com/openai/v1/chat/completions",
                data=payload, headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=15) as r:
                d = json.loads(r.read().decode())
                return d["choices"][0]["message"]["content"][:2000]
        except Exception as e:
            print("Groq failed:", e)
    return None

def do_math(t):
    t=t.lower().replace("x","*").replace("×","*").replace(",","")
    m=re.search(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)", t)
    if m: return f"{m.group(1)}% of {m.group(2)} = {(float(m.group(1))/100)*float(m.group(2)):.2f}"
    m=re.search(r"(\d+(?:\.\d+)?)\s*([\+\-\*/])\s*(\d+(?:\.\d+)?)", t)
    if m:
        a,op,b=float(m.group(1)),m.group(2),float(m.group(3))
        res={"+":a+b,"-":a-b,"*":a*b,"/":(a/b if b!=0 else 0)}[op]
        return f"{m.group(1)} {op} {m.group(3)} = {res:g}"
    return None

def brain(orig):
    low=orig.lower().strip()
    # Keep FORANEO answers instant + correct - never let LLM hallucinate price
    if "price" in low or "rental" in low or "rent" in low or "1100" in low:
        return "RENTAL: R1100 / month. Includes FORANEO NET + FOREGO + AI. Lives in your website, app, or as an app. Contact 0671764450 / foraneo0000@gmail.com"
    if "timetable" in low: return f"For timetables, check latest on {SITE} - foraneo updates timetables there. Tell me which department / timetable, I will help you read it. Contact: {EMAIL} • {PHONE}"
    if "bee" in low or "affidavit" in low: return f"FORANEO (PTY) LTD has a BEE affidavit. For latest document, check {SITE} or contact {EMAIL} • {PHONE}."
    if "department" in low: return f"FORANEO (PTY) LTD has four departments. One is FORANEO NET - installs FORANEO_AI in websites, apps, and as an app. For full list, check {SITE}."
    if "foraneo" in low or "company" in low or "who are you" in low:
        return f"FORANEO (PTY) LTD - Department: FORANEO NET - AI: FORANEO_AI - Motto: FOREGO - Owner: {EMAIL} - {PHONE} - Source: {SITE}. FORANEO NET: we install FORANEO_AI in websites, apps, and as an app. It can translate, read website data, talk to customers, contact customers, make work faster, generate designs, logos, edit pictures + videos, assist school works. Rental: R1100/month."
    if "my name is" in low:
        m=re.search(r"my name is ([a-z ]+)", low)
        if m:
            session["name"]=m.group(1).strip().title()
            return f"Nice to meet you, {session['name']}! I will remember you. — forego. What do you need?"
    if "what is my name" in low:
        n=session.get("name")
        return f"Your name is {n}." if n else "You haven't told me your name yet. Say: My name is..."

    # Everything else -> REAL LLM like ChatGPT
    history = session.get("chat_history", [])
    # Maths fast path still works, but LLM can also do it
    llm = call_llm(orig, history)
    if llm:
        # Save memory like ChatGPT
        history.append({"role": "user", "content": orig})
        history.append({"role": "assistant", "content": llm})
        session["chat_history"] = history[-12:]  # keep last 12
        return llm

    # Fallback if LLM is down
    if re.search(r"\d", low):
        r = do_math(low)
        if r: return r
    return f"I hear you: '{orig}'. My brain is loading - try again in 10 seconds. — forego"

@app.route("/api/chat", methods=["GET","POST"])
def api_chat():
    data=request.get_json(silent=True) or {}
    orig=data.get("message") or request.args.get("msg") or request.args.get("message") or ""
    if not orig.strip(): return jsonify({"reply":"Say something - I am listening. — forego"})
    return jsonify({"reply": brain(orig)})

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
def clients():
    if not session.get("admin"): return jsonify({"error":"login"}),401
    return jsonify([])
@app.route("/api/admin/add-client", methods=["POST"])
def add_client(): return jsonify({"key":"FORANEO-1234","ok":True})
@app.route("/api/admin/toggle/<int:id>", methods=["POST"])
def toggle(id): return jsonify({"ok":True})
@app.route("/login")
def login(): return "Google login coming soon - use Email login in the app for now. <a href='/'>Back</a>"
@app.route("/logout")
def logout():
    session.clear(); return "Logged out. <a href='/'>Back</a>"
@app.route("/health")
def health(): return {"status":"ok","version":"LLM-CHATGPT-LIKE"}