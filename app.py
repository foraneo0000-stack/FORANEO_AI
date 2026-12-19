from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return """
    <div style="font-family:Arial;text-align:center;padding:40px">
    <h1 style="color:#2b7cff">FORANEO_AI IS LIVE</h1>
    <p>FORANEO (PTY) LTD - FORANEO NET - FOREGO</p>
    <p>Owner: foraneo0000@gmail.com - 0671764450</p>
    <p>Rental: R1100 / month</p>
    </div>
    """

@app.route("/health")
def health():
    return {"status": "ok", "app": "FORANEO_AI"}