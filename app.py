from flask import Flask, jsonify, request
app = Flask(__name__)

@app.route("/")
def home():
    return """
    <!DOCTYPE html><html><head><meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>FORANEO_AI - FORANEO (PTY) LTD</title>
    <style>
    body{font-family:Arial;margin:0;background:#f6f8ff;color:#222}
    .top{background:#1a2cff;color:white;padding:22px;text-align:center}
    .top h1{margin:0;font-size:28px} .top p{margin:6px 0 0;opacity:.9}
    .wrap{max-width:700px;margin:auto;padding:16px}
    .card{background:white;padding:18px;border-radius:14px;margin:12px 0;box-shadow:0 2px 10px #ddd}
    button{padding:12px 16px;margin:5px;border:0;border-radius:10px;background:#1a2cff;color:white;font-size:16px}
    button.green{background:#00a651} button.dark{background:#222}
    input{width:92%;padding:13px;border:1px solid #ddd;border-radius:10px;font-size:16px}
    #answer{background:#eef2ff;padding:16px;border-radius:10px;min-height:60px;margin-top:12px;font-size:16px}
    .grid{display:flex;gap:10px;flex-wrap:wrap} .grid div{flex:1;min-width:140px;background:#f0f4ff;padding:14px;border-radius:10px;text-align:center}
    </style></head><body>
    <div class="top"><h1>FORANEO_AI</h1><p>FORANEO (PTY) LTD | FORANEO NET | FOREGO</p><p>Rental R1100 / month | 0671764450 | foraneo0000@gmail.com</p></div>
    <div class="wrap">

    <div class="card"><h2>🤖 Ask FORANEO_AI</h2>
    <input id="q" placeholder="Type e.g. price, services, contact, hello...">
    <br><br>
    <button onclick="ask(document.getElementById('q').value)">Ask AI</button>
    <button class="green" onclick="ask('price')">💰 Price</button>
    <button class="dark" onclick="ask('services')">🛠️ Services</button>
    <div id="answer">Hello! I am FORANEO_AI. Type a question or tap a button.</div>
    </div>

    <div class="card"><h2>Our Services</h2><div class="grid">
    <div><b>FORANEO NET</b><br><button onclick="ask('foraneo net')">View</button></div>
    <div><b>FOREGO</b><br><button onclick="ask('forego')">View</button></div>
    <div><b>AI Assistant</b><br><button onclick="ask('ai')">View</button></div>
    </div></div>

    <div class="card"><h2>Quick Actions</h2>
    <button onclick="ask('contact')">📞 Contact Us</button>
    <button onclick="ask('rental')">🏠 Rental Info</button>
    <button onclick="ask('hello')">👋 Say Hello</button>
    </div>

    <p style="text-align:center;color:#888;font-size:13px">FORANEO_AI MAIN V3 - Live</p>
    </div>
    <script>
    async function ask(msg){
      if(!msg) msg='hello';
      var box=document.getElementById('answer');
      box.innerText='Thinking...';
      try{
        let r=await fetch('/chat?msg='+encodeURIComponent(msg));
        let d=await r.json(); box.innerText=d.reply;
      }catch(e){ box.innerText='Error - check connection and try again'; }
    }
    </script></body></html>
    """

@app.route("/chat")
def chat():
    msg = request.args.get("msg","").lower()
    if "price" in msg or "rental" in msg or "1100" in msg:
        return jsonify({"reply": "RENTAL: R1100 / month for FORANEO_AI. Includes FORANEO NET + FOREGO + AI Assistant. Contact: 0671764450 / foraneo0000@gmail.com"})
    if "foraneo net" in msg or "net" in msg:
        return jsonify({"reply": "FORANEO NET: Our network platform - connect, share and grow your business online with FORANEO."})
    if "forego" in msg:
        return jsonify({"reply": "FOREGO: Our smart business tool - manage, track and grow. Part of FORANEO (PTY) LTD."})
    if "service" in msg or "ai" in msg:
        return jsonify({"reply": "Services: 1) FORANEO NET 2) FOREGO 3) AI Assistant 4) Business Tools. All included in R1100/month rental."})
    if "contact" in msg:
        return jsonify({"reply": "Contact FORANEO: Phone 0671764450 | Email foraneo0000@gmail.com | FORANEO (PTY) LTD"})
    return jsonify({"reply": "Hello! I am FORANEO_AI, live and working. Ask me about Price, Services, FORANEO NET, FOREGO or Contact."})

@app.route("/health")
def health():
    return {"status":"ok","version":"MAIN V3"}