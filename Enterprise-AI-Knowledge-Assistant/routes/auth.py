from flask import Blueprint, render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user, login_required, current_user
from database.crud import get_user_by_username, get_user_by_email, create_user, log_event, record_activity
from utils.helpers import json_response

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        if request.is_json:
            data = request.get_json()
            username = data.get("username", "").strip()
            email = data.get("email", "").strip().lower()
            password = data.get("password", "")
        else:
            username = request.form.get("username", "").strip()
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

        if not username or not email or not password:
            msg = "All fields (username, email, password) are required."
            return json_response(False, msg, status_code=400) if request.is_json else (flash(msg, "danger"), render_template("register.html"))[1]

        if get_user_by_username(username):
            msg = f"Username '{username}' is already taken."
            return json_response(False, msg, status_code=400) if request.is_json else (flash(msg, "danger"), render_template("register.html"))[1]

        if get_user_by_email(email):
            msg = f"Email '{email}' is already registered."
            return json_response(False, msg, status_code=400) if request.is_json else (flash(msg, "danger"), render_template("register.html"))[1]

        user = create_user(username=username, email=email, password=password, role="user")
        log_event(user.id, "USER_REGISTER", "INFO", f"Registered new user '{username}'.")
        record_activity(user.id, "USER_REGISTER", "Registered a new account.")

        if request.is_json:
            return json_response(True, "Registration successful! You can now log in.", {"user": user.to_dict()})
        
        flash("Registration successful! Please log in.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")

@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("dashboard.dashboard"))

    if request.method == "POST":
        if request.is_json:
            data = request.get_json()
            username = data.get("username", "").strip()
            password = data.get("password", "")
        else:
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

        user = get_user_by_username(username) or get_user_by_email(username)
        
        if not user or not user.check_password(password):
            msg = "Invalid username or password."
            return json_response(False, msg, status_code=401) if request.is_json else (flash(msg, "danger"), render_template("login.html"))[1]

        login_user(user)
        log_event(user.id, "USER_LOGIN", "INFO", f"User '{user.username}' logged in.")
        record_activity(user.id, "USER_LOGIN", "User logged into the platform.")

        if request.is_json:
            return json_response(True, "Login successful!", {"user": user.to_dict(), "redirect": url_for("dashboard.dashboard")})

        flash(f"Welcome back, {user.username}!", "success")
        next_page = request.args.get("next")
        return redirect(next_page or url_for("dashboard.dashboard"))

    return render_template("login.html")

@auth_bp.route("/logout", methods=["GET", "POST"])
@login_required
def logout():
    log_event(current_user.id, "USER_LOGOUT", "INFO", f"User '{current_user.username}' logged out.")
    record_activity(current_user.id, "USER_LOGOUT", "Logged out of session.")
    logout_user()
    if request.is_json:
        return json_response(True, "Logged out successfully.")
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
