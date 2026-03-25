# ============================================================
#  AI-Coin Change — Flask Backend
#  app.py — Main entry point
# ============================================================

from flask import Flask, render_template
from flask_cors import CORS
from routes import register_routes

app = Flask(__name__)
CORS(app)

# Serve the frontend
@app.route("/")
def index():
    return render_template("index.html")

# Register all API routes
register_routes(app)

if __name__ == "__main__":
    print("\n🪙  AI-Coin Change Backend running at http://localhost:5000\n")
    app.run(debug=True, port=5000)
