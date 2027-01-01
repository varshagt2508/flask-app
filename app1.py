
import os
from urllib.parse import quote_plus

from flask import Flask, render_template, request, redirect, url_for
from pymongo import MongoClient
from dotenv import load_dotenv
import pymongo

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


# Success page
@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=False)
