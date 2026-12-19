from flask import Flask, jsonify, request
app = Flask(__name__)

@app.route("/")
def home():
    return """
    <div style="font-family:Arial;text-align:center;padding:30px;max-width:600px;margin:auto">
    <h1 style="color:#2b7cff">FORANEO_AI</h1>
    <p>FORANEO (PTY) LTD - FORANEO NET - FOREGO</p>
    <p>Owner: foraneo0000@gmail.com - 0671764450</p>
    <p>Rental: R1100 / month</p>
    <hr>
    <button onclick="ask('hello')" style="padding:12px 20px;margin:5px;font-size:16px">Say Hello</button>
    <button onclick="ask('price')" style="padding:12px 20px;margin:5px;font-size:16px">Price?</button>
    <button onclick="ask('services')" style="padding:12px 20px;margin:5px;font-size:16px">Services</button>
    <div id="answer" style="margin-top:20px;padding:20px;background:#f0f4ff;border-radius:10px;min-height:60px">Tap a button above...</div>
    <script>
    async function ask(msg){
      document.getElementById('answer').innerText = 'Thinking...';
      let r = await fetch('/chat?msg=' + msg);
      let d = await r.json();
      document.getElementById('answer').innerText = d.reply;
    }
    </script>
    </div>
    """

@app.route("/chat")
def chat():
    msg = request.args.get("msg","").lower()
    if "price" in msg:
        return jsonify({"reply": "Rental is R1100 / month. Contact 0671764450 or foraneo0000@gmail.com"})
    if "service" in msg:
        return jsonify({"reply": "FORANEO_AI services: FORANEO NET, FOREGO, AI Assistant, Business Tools"})
    return jsonify({"reply": "Hello! I am FORANEO_AI. I am live and working. Ask me about Price or Services."})

@app.route("/health")
def health():
    return {"status": "ok"}