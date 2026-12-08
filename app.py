import os
import sqlite3

from flask import Flask, render_template
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask application
app = Flask(__name__, instance_relative_config=True)

app.config["SECRET_KEY"] = os.getenv(
    "SECRET_KEY",
    "development-secret-key"
)

# Database location
DATABASE = os.path.join(app.instance_path, "webverse.db")


# Connect to database
def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# Initialize database
def initialize_database():
    os.makedirs(app.instance_path, exist_ok=True)

    connection = get_db_connection()

    schema_path = os.path.join(
        app.root_path,
        "database",
        "schema.sql"
    )

    with open(schema_path, "r", encoding="utf-8") as file:
        connection.executescript(file.read())

    connection.commit()
    connection.close()


# Homepage
@app.route("/")
def home():
    return render_template("index.html")


# Custom 404 page
@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


# Start application
if __name__ == "__main__":
    initialize_database()

    app.run(debug=True)