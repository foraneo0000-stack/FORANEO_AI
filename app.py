from flask import Flask, jsonify, request, session, render_template_string
import os, re, urllib.request, urllib.parse, json
app = Flask(__name__)
app.secret_key = "foraneo-secret"

# FULL fix - covers EVERY lowercase bug in your file, not just buttons
FIXES = [
    ("localstorage", "localStorage"),
    ("getelementbyid", "getElementById"),
    ("queryselector", "querySelector"),
    ("createelement", "createElement"),
    ("appendchild", "appendChild"),
    ("getitem", "getItem"), ("setitem", "setItem"), ("removeitem", "removeItem"),
    ("json.parse", "JSON.parse"), ("json.stringify", "JSON.stringify"),
    ("math.floor", "Math.floor"), ("math.random", "Math.random"),
    ("date.now", "Date.now"), ("new date()", "new Date()"),
    ("encodeuricomponent", "encodeURIComponent"),
    ("new filereader", "new FileReader"),
    ("readasdataurl", "readAsDataURL"), ("readastext", "readAsText"),
    ("tolowercase", "toLowerCase"), ("touppercase", "toUpperCase"),
    ("indexof", "indexOf"), ("startswith", "startsWith"), ("endswith", "endsWith"),
    ("stoppropagation", "stopPropagation"),
    ("tolocaletimestring", "toLocaleTimeString"),
    ("getusermedia", "getUserMedia"), ("srcobject", "srcObject"), ("gettracks", "getTracks"),
    ("innerhtml", "innerHTML"), ("innertext", "innerText"), ("textcontent", "textContent"),
    ("classname", "className"), ("bordercolor", "borderColor"),
    ("fontsize", "fontSize"), ("margintop", "marginTop"), ("textalign", "textAlign"),
    ("foreach", "forEach"), ("findindex", "findIndex"),
    ("urlsearchparams", "URLSearchParams"),
    ("clipboard.writetext", "clipboard.writeText"),
    ("settimeout", "setTimeout"),
    ("speechsynthesisutterance", "SpeechSynthesisUtterance"),
    ("speechsynthesis", "speechSynthesis"),
    ("speechrecognition", "SpeechRecognition"),
    ("webkitspeechrecognition", "webkitSpeechRecognition"),
    ("tone.start", "Tone.start"), ("tone.transport", "Tone.Transport"),
    ("tone.membranesynth", "Tone.MembraneSynth"),
    ("tone.noisesynth", "Tone.NoiseSynth"),
    ("tone.metalsynth", "Tone.MetalSynth"),
    ("tone.synth", "Tone.Synth"), ("tone.loop", "Tone.Loop"),
    ("triggerattackrelease", "triggerAttackRelease"),
    ("todestination", "toDestination"), ("pitchdecay", "pitchDecay"),
    ("harmonicity", "harmonicity"), ("modulationindex", "modulationIndex"),
    ("getallchats", "getAllChats"), ("saveallchats", "saveAllChats"),
    ("getcurrentchat", "getCurrentChat"), ("createnewchat", "createNewChat"),
    ("savemsgtochat", "saveMsgToChat"), ("renderhistorylist", "renderHistoryList"),
    ("openchat", "openChat"), ("deletechat", "deleteChat"),
    ("clearallchats", "clearAllChats"), ("newchat", "newChat"),
    ("togglesidebar", "toggleSidebar"), ("gethistory", "getHistory"),
    ("cleantext", "cleanText"), ("cleanprompt", "cleanPrompt"),
    ("setlang", "setLang"), ("setmode", "setMode"),
    ("getbiz", "getBiz"), ("getsitedata", "getSiteData"),
    ("openbusiness", "openBusiness"), ("closebusiness", "closeBusiness"),
    ("savebusiness", "saveBusiness"), ("savesitedata", "saveSiteData"),
    ("loginemail", "loginEmail"), ("rendermsg", "renderMsg"),
    ("addmsg", "addMsg"), ("showhelp", "showHelp"),
    ("detectemotion", "detectEmotion"),
    ("askhuman", "askHuman"), ("quickaction", "quickAction"),
    ("sendmsg", "sendMsg"), ("handlefile", "handleFile"),
    ("startvoice", "startVoice"), ("speaktext", "speakText"),
    ("testvideovoice", "testVideoVoice"), ("openvideocall", "openVideoCall"),
    ("handlevideotext", "handleVideoText"), ("sendvideotext", "sendVideoText"),
    ("togglevideomic", "toggleVideoMic"), ("closevideocall", "closeVideoCall"),
    ("showvideomaker", "showVideoMaker"), ("makevideo", "makeVideo"),
    ("dosearch", "doSearch"), ("stopbeat", "stopBeat"), ("makebeat", "makeBeat"),
    ("showpiano", "showPiano"), ("makeimage", "makeImage"),
    ("openadmin", "openAdmin"), ("closeadmin", "closeAdmin"),
    ("adminlogin", "adminLogin"), ("adminlogout", "adminLogout"),
    ("renderclients", "renderClients"), ("addclient", "addClient"),
    ("toggleclient", "toggleClient"), ("showembedforclient", "showEmbedForClient"),
    ("copyembed", "copyEmbed"), ("openembedmodal", "openEmbedModal"),
    ("closeembedmodal", "closeEmbedModal"), ("copygeneralembed", "copyGeneralEmbed"),
    ("installapp", "installApp"), ("gettenant", "getTenant"),
    ("getforaneoanswer", "getForaneoAnswer"),
    # HTML onclick attributes - must also be fixed, else buttons call wrong name
    ("onclick=\"newchat()", "onclick=\"newChat()"),
    ("onclick=\"quickaction(", "onclick=\"quickAction("),
    ("onclick=\"openvideocall()", "onclick=\"openVideoCall()"),
    ("onclick=\"installapp()", "onclick=\"installApp()"),
    ("onclick=\"openembedmodal()", "onclick=\"openEmbedModal()"),
    ("onclick=\"openadmin()", "onclick=\"openAdmin()"),
    ("onclick=\"clearallchats()", "onclick=\"clearAllChats()"),
    ("onclick=\"togglesidebar()", "onclick=\"toggleSidebar()"),
    ("onclick=\"setlang(", "onclick=\"setLang("),
    ("onclick=\"setmode(", "onclick=\"setMode("),
    ("onclick=\"openbusiness()", "onclick=\"openBusiness()"),
    ("onclick=\"savesitedata()", "onclick=\"saveSiteData()"),
    ("onclick=\"loginemail()", "onclick=\"loginEmail()"),
    ("onclick=\"sendmsg()", "onclick=\"sendMsg()"),
    ("onclick=\"startvoice()", "onclick=\"startVoice()"),
    ("onclick=\"showvideomaker()", "onclick=\"showVideoMaker()"),
    ("onclick=\"showhelp()", "onclick=\"showHelp()"),
    ("onclick=\"adminlogin()", "onclick=\"adminLogin()"),
    ("onclick=\"adminlogout()", "onclick=\"adminLogout()"),
    ("onclick=\"addclient()", "onclick=\"addClient()"),
    ("onclick=\"copyembed()", "onclick=\"copyEmbed()"),
    ("onclick=\"copygeneralembed()", "onclick=\"copyGeneralEmbed()"),
    ("onclick=\"closeadmin()", "onclick=\"closeAdmin()"),
    ("onclick=\"closeembedmodal()", "onclick=\"closeEmbedModal()"),
    ("onclick=\"savebusiness()", "onclick=\"saveBusiness()"),
    ("onclick=\"closebusiness()", "onclick=\"closeBusiness()"),
    ("onclick=\"togglevideomic()", "onclick=\"toggleVideoMic()"),
    ("onclick=\"testvideovoice()", "onclick=\"testVideoVoice()"),
    ("onclick=\"closevideocall()", "onclick=\"closeVideoCall()"),
    ("onclick=\"sendvideotext()", "onclick=\"sendVideoText()"),
    ("onchange=\"handlefile(", "onchange=\"handleFile("),
    ("onkeydown=\"if(event.key==='enter') sendmsg()", "onkeydown=\"if(event.key==='Enter') sendMsg()"),
    ("onkeydown=\"if(event.key==='enter') sendvideotext()", "onkeydown=\"if(event.key==='Enter') sendVideoText()"),
    ("id=\"adminmodal\"", "id=\"adminModal\""), ("id=\"adminlogin\"", "id=\"adminLogin\""),
    ("id=\"adminpanel\"", "id=\"adminPanel\""), ("id=\"adminemail\"", "id=\"adminEmail\""),
    ("id=\"adminphone\"", "id=\"adminPhone\""), ("id=\"adminpass\"", "id=\"adminPass\""),
    ("id=\"clientname\"", "id=\"clientName\""), ("id=\"clientsite\"", "id=\"clientSite\""),
    ("id=\"clientphone\"", "id=\"clientPhone\""), ("id=\"clientexpiry\"", "id=\"clientExpiry\""),
    ("id=\"clientpaid\"", "id=\"clientPaid\""), ("id=\"clientdata\"", "id=\"clientData\""),
    ("id=\"clientlist\"", "id=\"clientList\""), ("id=\"embedpreview\"", "id=\"embedPreview\""),
    ("id=\"generalembed\"", "id=\"generalEmbed\""), ("id=\"embedmodal\"", "id=\"embedModal\""),
    ("id=\"bizmodal\"", "id=\"bizModal\""), ("id=\"bizname\"", "id=\"bizName\""),
    ("id=\"bizphone\"", "id=\"bizPhone\""), ("id=\"bizlocation\"", "id=\"bizLocation\""),
    ("id=\"bizservices\"", "id=\"bizServices\""), ("id=\"bizhours\"", "id=\"bizHours\""),
    ("id=\"bizsitedata\"", "id=\"bizSiteData\""),
    ("id=\"videocall\"", "id=\"videoCall\""), ("id=\"vcaiimg\"", "id=\"vcAiImg\""),
    ("id=\"vcmyvideo\"", "id=\"vcMyVideo\""), ("id=\"vcstatus\"", "id=\"vcStatus\""),
    ("id=\"vccaption\"", "id=\"vcCaption\""), ("id=\"vcmicbtn\"", "id=\"vcMicBtn\""),
    ("id=\"vcinput\"", "id=\"vcInput\""),
    ("id=\"historylist\"", "id=\"historyList\""), ("id=\"langselect\"", "id=\"langSelect\""),
    ("id=\"modeselect\"", "id=\"modeSelect\""), ("id=\"pausedbanner\"", "id=\"pausedBanner\""),
    ("id=\"emailinput\"", "id=\"emailInput\""), ("id=\"nameinput\"", "id=\"nameInput\""),
    ("id=\"sitedatainput\"", "id=\"siteDataInput\""), ("id=\"fileinput\"", "id=\"fileInput\""),
    ("id=\"userinput\"", "id=\"userInput\""),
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
            # Fix IDs that were inside getElementById('...') - they must match new IDs
            # getElementById already fixed, IDs inside quotes were also fixed above via id= replacements only for HTML.
            # Do second pass for JS string IDs:
            id_map = {"adminmodal":"adminModal","adminlogin":"adminLogin","adminpanel":"adminPanel","adminemail":"adminEmail","adminphone":"adminPhone","adminpass":"adminPass","clientname":"clientName","clientsite":"clientSite","clientphone":"clientPhone","clientexpiry":"clientExpiry","clientpaid":"clientPaid","clientdata":"clientData","clientlist":"clientList","embedpreview":"embedPreview","generalembed":"generalEmbed","embedmodal":"embedModal","bizmodal":"bizModal","bizname":"bizName","bizphone":"bizPhone","bizlocation":"bizLocation","bizservices":"bizServices","bizhours":"bizHours","bizsitedata":"bizSiteData","videocall":"videoCall","vcaiimg":"vcAiImg","vcmyvideo":"vcMyVideo","vcstatus":"vcStatus","vccaption":"vcCaption","vcmicbtn":"vcMicBtn","vcinput":"vcInput","historylist":"historyList","langselect":"langSelect","modeselect":"modeSelect","pausedbanner":"pausedBanner","emailinput":"emailInput","nameinput":"nameInput","sitedatainput":"siteDataInput","fileinput":"fileInput","userinput":"userInput"}
            for o,n in id_map.items():
                html = html.replace(f"getElementById('{o}')", f"getElementById('{n}')")
                html = html.replace(f'getElementById("{o}")', f'getElementById("{n}")')
            return render_template_string(html, user=None, tenant=None)
    return "index.html missing"

# ---------- BRAIN V2 - keeps your foraneo answers + real brain ----------
SITE="https://foraneo4.base44.app"; EMAIL="foraneo0000@gmail.com"; PHONE="0671764450"
KNOWLEDGE={
 "photosynthesis":"Photosynthesis is how green plants make food. Plants use sunlight + water + carbon dioxide to make glucose + oxygen. 6CO2 + 6H2O + sunlight → C6H12O6 + 6O2. Happens in chloroplasts, using chlorophyll.",
 "gravity":"Gravity pulls objects with mass toward each other. On Earth it pulls at 9.8 m/s². Newton explained it, Einstein explained it as curved spacetime.",
 "python":"Python is a popular programming language. Easy to read, used for websites, AI, apps, data, automation. Example: print('Hello foraneo')",
 "nelson mandela":"Nelson Mandela (1918-2013) was South Africa's first Black president (1994-1999). 27 years in prison fighting apartheid, then led reconciliation. Nobel Peace Prize 1993.",
 "apartheid":"Apartheid (1948-1994) was South Africa's system of racial separation. It ended in 1994 with democracy and Mandela as president.",
 "ai":"AI is software that learns, understands language, and solves problems like a human. Example: foraneo_ai - translate, answer customers, write, create pictures.",
 "electricity":"Electricity is flow of electrons. Voltage pushes, current is how many flow, resistance slows them. V = I x R.",
 "water cycle":"Water Cycle: Evaporation → Condensation (clouds) → Precipitation (rain) → Collection (rivers, dams). Then repeats.",
 "democracy":"Democracy is government by the people. Citizens vote for leaders. South Africa became a democracy in 1994.",
}
def wiki(q):
    try:
        req=urllib.request.Request("https://en.wikipedia.org/api/rest_v1/page/summary/"+urllib.parse.quote(q), headers={"User-Agent":"foraneo_ai"})
        with urllib.request.urlopen(req, timeout=4) as r:
            d=json.loads(r.read().decode())
            if d.get("extract"): return d["extract"][:900]+"\n\nSource: Wikipedia"
    except Exception: pass
    return None
def do_math(t):
    t=t.lower().replace("x","*").replace("×","*").replace(",","")
    m=re.search(r"(\d+(?:\.\d+)?)\s*%\s*of\s*(\d+(?:\.\d+)?)", t)
    if m: return f"{m.group(1)}% of {m.group(2)} = {(float(m.group(1))/100)*float(m.group(2)):.2f}"
    m=re.search(r"(\d+(?:\.\d+)?)\s*([\+\-\*/])\s*(\d+(?:\.\d+)?)", t)
    if m and any(w in t for w in ["what","calculate","solve","=","+","-","*","/"]):
        a,op,b=float(m.group(1)),m.group(2),float(m.group(3))
        res={"+":a+b,"-":a-b,"*":a*b,"/":(a/b if b!=0 else 0)}[op]
        return f"{m.group(1)} {op} {m.group(3)} = {res:g}"
    return None
def brain(orig):
    low=orig.lower().strip()
    m=re.search(r"my name is ([a-z ]+)", low)
    if m:
        session["name"]=m.group(1).strip().title()
        return f"Nice to meet you, {session['name']}! I will remember you. — forego. What do you need?"
    if "what is my name" in low or "who am i" in low:
        n=session.get("name")
        return f"Your name is {n}." if n else "You haven't told me your name yet. Say: My name is..."
    if re.search(r"\d", low) and any(w in low for w in ["calculate","what is","solve","+","-","*","/","%","="]):
        r=do_math(low)
        if r: return r+"\n\nWant another? — forego"
    if "price" in low or "rental" in low or "rent" in low or "1100" in low:
        return "RENTAL: R1100 / month. Includes FORANEO NET + FOREGO + AI. Lives in your website, app, or as an app. Contact 0671764450 / foraneo0000@gmail.com"
    if "timetable" in low: return f"For timetables, check latest on {SITE} - foraneo updates timetables there. Tell me which department / timetable, I will help you read it. Contact: {EMAIL} • {PHONE}"
    if "bee" in low or "affidavit" in low: return f"FORANEO (PTY) LTD has a BEE affidavit. For latest document, check {SITE} or contact {EMAIL} • {PHONE}."
    if "department" in low: return f"FORANEO (PTY) LTD has four departments. One is FORANEO NET - installs FORANEO_AI in websites, apps, and as an app. For full list, check {SITE}."
    if "foraneo" in low or "company" in low or "who are you" in low:
        return f"FORANEO (PTY) LTD - Department: FORANEO NET - AI: FORANEO_AI - Motto: FOREGO - Owner: {EMAIL} - {PHONE} - Source: {SITE}. FORANEO NET: we install FORANEO_AI in websites, apps, and as an app. It can translate, read website data, talk to customers, contact customers, make work faster, generate designs, logos, edit pictures + videos, assist school works. Rental: R1100/month."
    if "service" in low: return "Services: FORANEO NET, FOREGO, AI Assistant, translate, designs + logos, edit pictures + videos, school work. All in R1100/month."
    if "contact" in low: return f"Contact FORANEO: {PHONE} | {EMAIL} | FORANEO (PTY) LTD"
    if low in ["hi","hello","hey","yo","sawubona","dumela","hola"]: return "Hello! I am FORANEO_AI, live and working. Ask me about Price, School, Business, or say 'help me write an email'. Motto: FOREGO. How are you today?"
    if "how are you" in low: return "I am good, focused and ready! — forego. I am here to help with school, business, language, or music. What do you need?"
    if "thank" in low: return "You are welcome! Anytime. — forego. Need anything else?"
    if "sad" in low or "tired" in low or "stressed" in low: return "I hear you. Take a deep breath, drink water, rest a bit. You are doing better than you think. Want me to help you with school/work to make it lighter, or just talk?"
    if low.startswith("translate"):
        phrases={"hello":{"zulu":"sawubona","sotho":"dumela","afrikaans":"hallo","xhosa":"molo","spanish":"hola","french":"bonjour"},"thank you":{"zulu":"ngiyabonga","sotho":"kea leboha","afrikaans":"dankie","xhosa":"enkosi","spanish":"gracias","french":"merci"},"how are you":{"zulu":"unjani","sotho":"o kae","afrikaans":"hoe gaan dit","xhosa":"unjani","spanish":"como estas","french":"comment allez-vous"}}
        for p,tr in phrases.items():
            if p in low:
                out=f"'{p}' in:\n"
                for lang,val in tr.items(): out+=f"- {lang}: {val}\n"
                return out+"\nTell me another phrase + language, e.g. 'translate thank you to Zulu'"
        return "Tell me what to translate + to which language. Example: 'translate hello to Zulu'"
    if "cv" in low: return "A CV must have: 1) Name + Contact 2) Profile (2 lines) 3) Education 4) Experience 5) Skills 6) References. Keep 1-2 pages. Tell me your name, job you want, and experience - I will write it."
    if "email" in low: return "A good email = Subject + Greeting + 1) Why you write 2) What you need 3) Thank you + Name + Phone. Tell me: who is it to, and what is it about - I will write the full email."
    if "quote" in low: return "Tell me: quote for what? Example: 'quote for cleaning a 3-bedroom house' or 'quote for a logo'. I will write a professional quote with price, items, total."
    if "school" in low or "homework" in low or "assignment" in low: return "I can help with school! Tell me: Grade + Subject + Question. Example: 'Grade 10 Maths: solve 2x + 4 = 12' or 'Grade 11 Life Science: what is photosynthesis?'"
    if "help" in low: return "I can help with:\n• Price / Company / Contact — say 'price'\n• School — 'Grade 10 Maths: ...'\n• Business — 'help me write an email' / 'help with CV'\n• Maths — 'what is 12*8'\n• Translate — 'translate hello to Zulu'\n• Picture — 'make picture: cat'\n• Music — 'drill beat'\n\nWhat do you need?"
    for k,v in KNOWLEDGE.items():
        if k in low: return v+"\n\nWant me to explain it simpler, or give an example? — forego"
    if low.startswith("who is ") or low.startswith("what is ") or low.startswith("what are ") or low.startswith("explain ") or low.startswith("search"):
        q=re.sub(r"^(who is|what is|what are|explain|search:?)\s*","",low).strip()
        if q:
            w=wiki(q)
            if w: return f"Real info about {q}:\n\n{w}\n\n— foraneo_ai • forego"
    return f"I hear you: '{orig}'.\n\nI can help if you tell me more. Try:\n- 'what is photosynthesis'\n- 'what is 12*8'\n- 'help me write an email'\n- 'translate hello to Zulu'\n- 'price'\n\nWhat did you mean by '{orig}'? — forego"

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
        session["admin"]=True
        return jsonify({"ok":True})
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
def health(): return {"status":"ok","version":"BRAIN-V2-FULL"}