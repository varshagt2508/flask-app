
import os
from urllib.parse import quote_plus

from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from dotenv import load_dotenv
import pymongo
import json
from flask import Flask, render_template, request, redirect, url_for, jsonify

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Read MongoDB credentials securely
# Read MongoDB Atlas connection string directly from .env
MONGODB_URI = os.getenv("MONGODB_URI")

if not MONGODB_URI:
    raise ValueError("MONGODB_URI is missing.")

client = pymongo.MongoClient(MONGODB_URI)

db = client.test
collection = db["flask_app"]


# Verify MongoDB connection
try:
    client.admin.command("ping")
    print("MongoDB connected successfully!")
except Exception:
    app.logger.exception("MongoDB connection failed")
    raise SystemExit("Unable to connect to MongoDB Atlas.")


# Display registration form
@app.route("/")
def home():
    return render_template("index.html")


# Submit form data
@app.route("/submit", methods=["POST"])
def submit():
    name = request.form.get("name", "").strip()
    email = request.form.get("email", "").strip()

    if not name or not email:
        return render_template(
            "index.html",
            error="Please fill in all fields."
        )

    try:
        collection.insert_one({
            "name": name,
            "email": email
        })

        return redirect(url_for("success"))

    except Exception:
        app.logger.exception("Data insertion failed")
        return render_template(
            "index.html",
            error="Data submission failed. Please try again."
        )

@app.route("/api")
def api():
    data_path = os.path.join(app.root_path, "data.json")
    with open(data_path, "r", encoding="utf-8") as f:
        payload = json.load(f)
    return jsonify(payload)

# Submit to-do item
@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():
    json_data = request.get_json(silent=True) or {}

    item_name = (request.form.get("itemName") or json_data.get("itemName") or "").strip()
    item_description = (
        request.form.get("itemDescription")
        or json_data.get("itemDescription")
        or ""
    ).strip()

    if not item_name or not item_description:
        if request.is_json:
            return {"error": "itemName and itemDescription are required."}, 400
        return render_template(
            "index.html",
            error="Please provide both Item Name and Item Description."
        ), 400

    try:
        result = db["todo_items"].insert_one({
            "itemName": item_name,
            "itemDescription": item_description
        })

        if request.is_json:
            return {
                "status": "saved",
                "id": str(result.inserted_id)
            }, 201

        return redirect(url_for("success"))

    except Exception:
        app.logger.exception("To-do item insertion failed")
        if request.is_json:
            return {"error": "Failed to save to-do item."}, 500
        return render_template(
            "index.html",
            error="Could not save to-do item. Please try again."
        ), 500
# Success page
@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=False)
# reference: https://www.mongodb.com/docs/drivers/pymongo/