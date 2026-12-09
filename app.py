import os
import sqlite3
import uuid
from datetime import datetime

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash, session
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

from services.ai_bridge import analyze_incident

# Load environment variables
load_dotenv()

# Initialize Flask application
app = Flask(__name__, instance_relative_config=True)
app.secret_key = "smartrescue-secret-key-2026"

app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "development-secret-key")

# Folder where uploaded emergency photos will be saved
UPLOAD_FOLDER = os.path.join(app.root_path, "static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

# Database location
DATABASE = os.path.join(app.instance_path, "webverse.db")


# --- HELPER FUNCTIONS ---

def get_db_connection():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    os.makedirs(app.instance_path, exist_ok=True)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    connection = get_db_connection()
    schema_path = os.path.join(app.root_path, "database", "schema.sql")

    with open(schema_path, "r", encoding="utf-8") as file:
        connection.executescript(file.read())

    connection.commit()
    connection.close()


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def generate_incident_code():
    year = datetime.now().year
    short_id = uuid.uuid4().hex[:6].upper()
    return f"SR-{year}-{short_id}"


# --- WEB PAGE ROUTES (Member 1 - Frontend) ---

@app.route("/")
def home():
    return render_template("index.html")
@app.route("/report", methods=["GET", "POST"])
def report_emergency():
    # If the user just opened the page, show the form
    if request.method == "GET":
        return render_template("report.html")

    # If the user clicked Submit (POST), read Member 1's exact form fields
    category = (request.form.get("category") or "").strip()
    description = (request.form.get("description") or "").strip()
    location = (request.form.get("location") or "").strip()
    contact = (request.form.get("contact") or "").strip()
    confirmation = request.form.get("confirmation")

    # 1. Validate required fields
    if not description or not location:
        return render_template(
            "report.html",
            error="Please fill in both the incident description and location."
        ), 400

    if not confirmation:
        return render_template(
            "report.html",
            error="Please check the confirmation box before submitting."
        ), 400

    # 2. Safely save uploaded image (if provided)
    image_path = None
    if "image" in request.files:
        file = request.files["image"]
        if file and file.filename != "":
            if not allowed_file(file.filename):
                return render_template(
                    "report.html",
                    error="Invalid image format. Please upload PNG, JPG, JPEG, GIF, or WEBP."
                ), 400
            safe_name = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4().hex}_{safe_name}"
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], unique_name))
            image_path = f"uploads/{unique_name}"

    # 3. Connect to SQLite & run AI helper (Member 3's integration point)
    connection = get_db_connection()
    recent_rows = connection.execute(
        "SELECT incident_code, description, latitude, longitude FROM incidents ORDER BY created_at DESC LIMIT 20"
    ).fetchall()
    recent_incidents = [dict(row) for row in recent_rows]

    ai_result = analyze_incident(
        description=description,
        recent_incidents=recent_incidents
    )

    # Use the user's selected category if provided, otherwise use AI's category
    final_category = category if category else ai_result.get("category", "Other")
    final_priority = ai_result.get("priority", "Medium")
    incident_code = generate_incident_code()

    # 4. Save into SQLite
    connection.execute(
        """
        INSERT INTO incidents (
            incident_code, reporter_contact, description,
            category, priority, status, location_text,
            image_path, is_duplicate, duplicate_of, ai_summary
        ) VALUES (?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?, ?)
        """,
        (
            incident_code,
            contact,
            description,
            final_category,
            final_priority,
            location,
            image_path,
            1 if ai_result.get("is_duplicate") else 0,
            ai_result.get("duplicate_of"),
            ai_result.get("ai_summary", "")
        )
    )
    connection.commit()
    connection.close()

    # 5. Show the success page with the generated Incident ID
    return render_template(
        "report_success.html",
        incident_code=incident_code,
        category=final_category,
        priority=final_priority,
        status="Pending",
        location=location
    )

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404


# --- API ROUTES (Used by Frontend, Admin Dashboard & Maps) ---

# 1. Submit a new emergency report
@app.route("/api/incidents", methods=["POST"])
def create_incident():
    # Accept either form data (with photo) or JSON data
    data = request.form if request.form else (request.get_json(silent=True) or {})

    description = (data.get("description") or "").strip()
    if not description:
        return jsonify({"error": "Description is required."}), 400

    reporter_name = (data.get("reporter_name") or "Anonymous").strip()
    reporter_contact = (data.get("reporter_contact") or "").strip()
    location_text = (data.get("location_text") or "").strip()

    # Convert latitude and longitude to numbers if provided
    try:
        latitude = float(data.get("latitude")) if data.get("latitude") else None
        longitude = float(data.get("longitude")) if data.get("longitude") else None
    except ValueError:
        return jsonify({"error": "Latitude and longitude must be valid numbers."}), 400

    # Safely save uploaded image (if one was attached)
    image_path = None
    if "image" in request.files:
        file = request.files["image"]
        if file and file.filename != "" and allowed_file(file.filename):
            safe_name = secure_filename(file.filename)
            unique_name = f"{uuid.uuid4().hex}_{safe_name}"
            file.save(os.path.join(app.config["UPLOAD_FOLDER"], unique_name))
            image_path = f"uploads/{unique_name}"

    connection = get_db_connection()

    # Fetch recent incidents so AI can check for duplicates
    recent_rows = connection.execute(
        "SELECT incident_code, description, latitude, longitude FROM incidents ORDER BY created_at DESC LIMIT 20"
    ).fetchall()
    recent_incidents = [dict(row) for row in recent_rows]

    # Ask AI helper (Member 3) to classify the emergency
    ai_result = analyze_incident(
        description=description,
        latitude=latitude,
        longitude=longitude,
        recent_incidents=recent_incidents
    )

    incident_code = generate_incident_code()

    # Save everything into SQLite
    connection.execute(
        """
        INSERT INTO incidents (
            incident_code, reporter_name, reporter_contact, description,
            category, priority, status, latitude, longitude, location_text,
            image_path, is_duplicate, duplicate_of, ai_summary
        ) VALUES (?, ?, ?, ?, ?, ?, 'Pending', ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            incident_code,
            reporter_name,
            reporter_contact,
            description,
            ai_result.get("category", "Other"),
            ai_result.get("priority", "Medium"),
            latitude,
            longitude,
            location_text,
            image_path,
            1 if ai_result.get("is_duplicate") else 0,
            ai_result.get("duplicate_of"),
            ai_result.get("ai_summary", "")
        )
    )
    connection.commit()
    connection.close()

    return jsonify({
        "message": "Emergency report submitted successfully!",
        "incident_code": incident_code,
        "category": ai_result.get("category", "Other"),
        "priority": ai_result.get("priority", "Medium"),
        "is_duplicate": ai_result.get("is_duplicate", False)
    }), 201


# 2. Get all incidents (with optional filters for Admin Dashboard)
@app.route("/api/incidents", methods=["GET"])
def get_incidents():
    category = request.args.get("category")
    priority = request.args.get("priority")
    status = request.args.get("status")

    query = "SELECT * FROM incidents WHERE 1=1"
    params = []

    if category:
        query += " AND category = ?"
        params.append(category)
    if priority:
        query += " AND priority = ?"
        params.append(priority)
    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY created_at DESC"

    connection = get_db_connection()
    rows = connection.execute(query, params).fetchall()
    connection.close()

    return jsonify([dict(row) for row in rows])


# 3. Track a single incident by its tracking code
@app.route("/api/incidents/<incident_code>", methods=["GET"])
def get_single_incident(incident_code):
    connection = get_db_connection()
    row = connection.execute(
        "SELECT * FROM incidents WHERE incident_code = ?",
        (incident_code,)
    ).fetchone()
    connection.close()

    if row is None:
        return jsonify({"error": "Incident not found."}), 404

    return jsonify(dict(row))


# 4. Update incident status (Admin Dashboard)
@app.route("/api/incidents/<incident_code>/status", methods=["PATCH"])
def update_incident_status(incident_code):
    data = request.get_json(silent=True) or {}
    new_status = data.get("status")

    allowed_statuses = {"Pending", "Verified", "Dispatched", "Resolved"}
    if new_status not in allowed_statuses:
        return jsonify({"error": f"Status must be one of: {', '.join(allowed_statuses)}"}), 400

    connection = get_db_connection()
    cursor = connection.execute(
        "UPDATE incidents SET status = ? WHERE incident_code = ?",
        (new_status, incident_code)
    )
    connection.commit()
    connection.close()

    if cursor.rowcount == 0:
        return jsonify({"error": "Incident not found."}), 404

    return jsonify({"message": "Status updated!", "incident_code": incident_code, "status": new_status})


# 5. Map data endpoint (Member 4 - Maps)
@app.route("/api/incidents/map", methods=["GET"])
def get_map_incidents():
    connection = get_db_connection()
    rows = connection.execute(
        """
        SELECT incident_code, category, priority, status, latitude, longitude, description
        FROM incidents
        WHERE latitude IS NOT NULL AND longitude IS NOT NULL
        ORDER BY created_at DESC
        """
    ).fetchall()
    connection.close()

    return jsonify([dict(row) for row in rows])


# 6. Analytics / Stats endpoint (Admin Dashboard)
# ==========================================
# ROLE-BASED ACCESS CONTROL DECORATORS
# ==========================================
def login_required(view_func):
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please log in to access this page.", "error")
            return redirect("/login")
        return view_func(*args, **kwargs)
    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            if "user_id" not in session:
                flash("Please log in to access this page.", "error")
                return redirect("/login")
            if session.get("user_role") not in allowed_roles:
                flash("Access denied. You do not have permission to view that page.", "error")
                return redirect("/")
            return view_func(*args, **kwargs)
        return wrapped_view
    return decorator


# ==========================================
# AUTHENTICATION ROUTES
# ==========================================
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    if not name or not email or not password:
        flash("All fields are required.", "error")
        return redirect("/register")

    if len(password) < 6:
        flash("Password must be at least 6 characters long.", "error")
        return redirect("/register")

    # Public registration always creates a citizen account
    password_hash = generate_password_hash(password)
    role = "citizen"

    connection = get_db_connection()
    try:
        connection.execute(
            "INSERT INTO users (name, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (name, email, password_hash, role)
        )
        connection.commit()
    except sqlite3.IntegrityError:
        connection.close()
        flash("An account with that email already exists.", "error")
        return redirect("/register")

    connection.close()
    flash("Registration successful! Please log in.", "success")
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template("login.html")

    email = (request.form.get("email") or "").strip().lower()
    password = request.form.get("password") or ""

    connection = get_db_connection()
    user = connection.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()
    connection.close()

    if user is None or not check_password_hash(user["password_hash"], password):
        flash("Invalid email or password.", "error")
        return redirect("/login")

    # Store user details in secure session
    session.clear()
    session["user_id"] = user["id"]
    session["user_name"] = user["name"]
    session["user_email"] = user["email"]
    session["user_role"] = user["role"]

    flash(f"Welcome back, {user['name']}!", "success")

    if user["role"] == "admin":
        return redirect("/admin")
    elif user["role"] == "responder":
        return redirect("/responder")
    return redirect("/")


@app.route("/logout", methods=["GET", "POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect("/login")


# ==========================================
# RESPONDER DASHBOARD ROUTE (PROTECTED)
# ==========================================
@app.route("/responder", methods=["GET"])
@role_required("responder", "admin")
def responder_dashboard():
    connection = get_db_connection()
    rows = connection.execute(
        """
        SELECT * FROM incidents
        WHERE status IN ('Pending', 'Reviewing', 'Dispatched')
        ORDER BY created_at DESC
        """
    ).fetchall()
    connection.close()

    incidents = [dict(row) for row in rows]
    return render_template("responder.html", incidents=incidents)

@app.route("/admin", methods=["GET"])
@role_required("admin")
def admin_dashboard():
    connection = get_db_connection()

    # Fetch all incidents, newest first
    rows = connection.execute(
    """
    SELECT incident_code, category, description, location_text,
           priority, status, created_at
    FROM incidents
    ORDER BY created_at DESC
    """
).fetchall()
    connection.close()

    incidents = [dict(row) for row in rows]

    # Calculate all dashboard statistics dynamically
    total_incidents = len(incidents)
    critical_count = sum(1 for i in incidents if i["priority"] == "Critical")
    high_count = sum(1 for i in incidents if i["priority"] == "High")
    medium_count = sum(1 for i in incidents if i["priority"] == "Medium")
    low_count = sum(1 for i in incidents if i["priority"] == "Low")
    pending_count = sum(1 for i in incidents if i["status"] == "Pending")
    resolved_count = sum(1 for i in incidents if i["status"] == "Resolved")

    return render_template(
        "admin.html",
        total_incidents=total_incidents,
        critical_count=critical_count,
        high_count=high_count,
        medium_count=medium_count,
        low_count=low_count,
        pending_count=pending_count,
        resolved_count=resolved_count,
        incidents=incidents
    )


@app.route("/admin/incident/<incident_code>", methods=["GET"])
def incident_details(incident_code):
    connection = get_db_connection()
    row = connection.execute(
        "SELECT * FROM incidents WHERE incident_code = ?",
        (incident_code,)
    ).fetchone()
    connection.close()

    if row is None:
        return render_template("404.html"), 404

    incident = dict(row)
    allowed_statuses = ["Pending", "Reviewing", "Dispatched", "Resolved"]

    return render_template(
        "incident_details.html",
        incident=incident,
        allowed_statuses=allowed_statuses
    )


@app.route("/admin/incident/<incident_code>/status", methods=["POST"])
def update_incident_status_admin(incident_code):
    new_status = (request.form.get("status") or "").strip()
    allowed_statuses = {"Pending", "Reviewing", "Dispatched", "Resolved"}

    if new_status not in allowed_statuses:
        flash("Invalid status selected.", "error")
        return redirect(url_for("incident_details", incident_code=incident_code))

    connection = get_db_connection()
    cursor = connection.execute(
        "UPDATE incidents SET status = ? WHERE incident_code = ?",
        (new_status, incident_code)
    )
    connection.commit()
    connection.close()

    if cursor.rowcount == 0:
        return render_template("404.html"), 404

    flash(f"Incident status updated to {new_status}.", "success")
    return redirect(url_for("incident_details", incident_code=incident_code))

@app.route("/citizen/dashboard", methods=["GET"])
@role_required("citizen", "admin")
def citizen_dashboard():
    connection = get_db_connection()
    rows = connection.execute(
        """
        SELECT incident_code, category, location_text, priority, status, created_at
        FROM incidents
        ORDER BY created_at DESC
        """
    ).fetchall()
    connection.close()

    incidents = [dict(row) for row in rows]
    return render_template("citizen_dashboard.html", incidents=incidents)
if __name__ == "__main__":
    initialize_database()
    app.run(debug=True)