import os
import requests
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "campustrack-flask-secret-key-1234")

# Backend API URL (use docker service name 'backend' in compose)
BACKEND_URL = os.getenv("BACKEND_URL", "http://backend:8000")


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "access_token" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function


def get_headers():
    token = session.get("access_token")
    if token:
        return {"Authorization": f"Bearer {token}"}
    return {}


@app.route("/health")
def health_check():
    return {"status": "ok", "service": "campustrack-frontend"}


@app.route("/")
def index():
    if "access_token" in session:
        return redirect(url_for("dashboard"))
    return render_template("landing.html")


# --- Auth Routes ---
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        data = {
            "name": request.form.get("name"),
            "email": request.form.get("email"),
            "password": request.form.get("password")
        }
        resp = requests.post(f"{BACKEND_URL}/auth/register", json=data)
        if resp.status_code == 200:
            session["access_token"] = resp.json().get("access_token")
            session["user"] = resp.json().get("user")
            flash("Registration successful!", "success")
            return redirect(url_for("dashboard"))
        else:
            flash(resp.json().get("detail", "Registration failed"), "danger")
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = {
            "email": request.form.get("email"),
            "password": request.form.get("password")
        }
        resp = requests.post(f"{BACKEND_URL}/auth/login", json=data)
        if resp.status_code == 200:
            session["access_token"] = resp.json().get("access_token")
            session["user"] = resp.json().get("user")
            flash("Logged in successfully.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash(resp.json().get("detail", "Login failed"), "danger")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "info")
    return redirect(url_for("index"))


# --- Dashboard ---
@app.route("/dashboard")
@login_required
def dashboard():
    # Fetch user's applications
    apps_resp = requests.get(f"{BACKEND_URL}/applications/", headers=get_headers())
    applications = apps_resp.json() if apps_resp.status_code == 200 else []

    # Fetch analytics for top cards
    analytics_resp = requests.get(f"{BACKEND_URL}/analytics/", headers=get_headers())
    stats = analytics_resp.json() if analytics_resp.status_code == 200 else {}
    
    return render_template("dashboard.html", applications=applications, stats=stats)


# --- Companies ---
@app.route("/companies", methods=["GET", "POST"])
@login_required
def companies():
    if request.method == "POST":
        data = {
            "name": request.form.get("name"),
            "location": request.form.get("location") or None,
            "website": request.form.get("website") or None
        }
        resp = requests.post(f"{BACKEND_URL}/companies/", json=data, headers=get_headers())
        if resp.status_code == 200:
            flash("Company added successfully!", "success")
        else:
            flash("Error adding company.", "danger")
        return redirect(url_for("companies"))

    resp = requests.get(f"{BACKEND_URL}/companies/", headers=get_headers())
    company_list = resp.json() if resp.status_code == 200 else []
    return render_template("companies.html", companies=company_list)


# --- Opportunities ---
@app.route("/opportunities", methods=["GET", "POST"])
@login_required
def opportunities():
    if request.method == "POST":
        data = {
            "company_id": int(request.form.get("company_id")),
            "role_title": request.form.get("role_title"),
            "type": request.form.get("type"),
            "stipend_ctc": request.form.get("stipend_ctc") or None,
            "eligibility": request.form.get("eligibility") or None,
            "deadline": request.form.get("deadline") or None,
            "link": request.form.get("link") or None
        }
        if not data["deadline"]:
            del data["deadline"]
            
        resp = requests.post(f"{BACKEND_URL}/opportunities/", json=data, headers=get_headers())
        if resp.status_code == 200:
            flash("Opportunity added successfully!", "success")
        else:
            flash(resp.json().get("detail", "Error adding opportunity"), "danger")
        return redirect(url_for("opportunities"))

    opp_resp = requests.get(f"{BACKEND_URL}/opportunities/", headers=get_headers())
    opp_list = opp_resp.json() if opp_resp.status_code == 200 else []
    
    comp_resp = requests.get(f"{BACKEND_URL}/companies/", headers=get_headers())
    comp_list = comp_resp.json() if comp_resp.status_code == 200 else []
    
    return render_template("opportunities.html", opportunities=opp_list, companies=comp_list)


# --- Applications ---
@app.route("/applications/add", methods=["GET", "POST"])
@login_required
def add_application():
    if request.method == "POST":
        data = {
            "opportunity_id": int(request.form.get("opportunity_id")),
            "stage": request.form.get("stage"),
            "applied_on": request.form.get("applied_on") or None,
            "notes": request.form.get("notes") or None
        }
        if not data["applied_on"]:
            del data["applied_on"]
            
        resp = requests.post(f"{BACKEND_URL}/applications/", json=data, headers=get_headers())
        if resp.status_code == 200:
            app_id = resp.json().get("id")
            flash("Application tracked successfully!", "success")
            return redirect(url_for("application_detail", app_id=app_id))
        else:
            flash(resp.json().get("detail", "Error adding application"), "danger")

    # Get opportunities to populate select dropdown
    opp_resp = requests.get(f"{BACKEND_URL}/opportunities/", headers=get_headers())
    opp_list = opp_resp.json() if opp_resp.status_code == 200 else []
    
    return render_template("add_application.html", opportunities=opp_list)


@app.route("/applications/<int:app_id>", methods=["GET", "POST"])
@login_required
def application_detail(app_id):
    if request.method == "POST":
        # Handle stage update
        data = {
            "stage": request.form.get("stage"),
            "notes": request.form.get("notes") or None
        }
        resp = requests.put(f"{BACKEND_URL}/applications/{app_id}/stage", json=data, headers=get_headers())
        if resp.status_code == 200:
            flash("Stage updated successfully!", "success")
        else:
            flash("Error updating stage.", "danger")
        return redirect(url_for("application_detail", app_id=app_id))

    resp = requests.get(f"{BACKEND_URL}/applications/{app_id}", headers=get_headers())
    if resp.status_code != 200:
        flash("Application not found", "warning")
        return redirect(url_for("dashboard"))
        
    application = resp.json()
    return render_template("application_detail.html", application=application)


# --- Analytics ---
@app.route("/analytics")
@login_required
def analytics():
    resp = requests.get(f"{BACKEND_URL}/analytics/", headers=get_headers())
    stats = resp.json() if resp.status_code == 200 else {}
    return render_template("analytics.html", stats=stats)


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0")
