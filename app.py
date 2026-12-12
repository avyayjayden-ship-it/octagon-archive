from flask import Flask, jsonify, render_template, request
from scraper import search_fighters, get_fighter, get_fight
import os

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/search")
def search():
    q = request.args.get("q", "").strip()
    if len(q) < 2:
        return jsonify({"fighters": [], "error": "Enter at least two characters."}), 400
    try:
        return jsonify({"fighters": search_fighters(q)})
    except Exception as exc:
        app.logger.exception("Fighter search failed")
        return jsonify({"fighters": [], "error": "The statistics source is temporarily unavailable. Please try again shortly."}), 502

@app.get("/api/fighter/<fighter_id>")
def fighter(fighter_id):
    try:
        data = get_fighter(fighter_id)
        return jsonify(data) if data else (jsonify({"error": "Fighter not found."}), 404)
    except Exception:
        app.logger.exception("Fighter detail failed")
        return jsonify({"error": "Could not load this fighter right now."}), 502

@app.get("/api/fight/<fight_id>")
def fight(fight_id):
    try:
        data = get_fight(fight_id)
        return jsonify(data) if data else (jsonify({"error": "Fight not found."}), 404)
    except Exception:
        app.logger.exception("Fight detail failed")
        return jsonify({"error": "Could not load this fight right now."}), 502

@app.get("/health")
def health():
    return jsonify({"ok": True, "app": "Octagon Archive"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=True)
