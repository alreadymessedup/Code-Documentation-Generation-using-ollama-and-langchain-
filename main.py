from flask import Flask, send_from_directory
from flask_cors import CORS
from app.routes import bp
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__, static_folder="ui", static_url_path="/ui")
CORS(app)
app.register_blueprint(bp, url_prefix="/api")

@app.route("/")
def index():
    return send_from_directory("ui", "index.html")

if __name__ == "__main__":
    app.run(debug=True, port=5000)