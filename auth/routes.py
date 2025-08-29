from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from flask_bcrypt import Bcrypt
from config import get_db

auth_bp = Blueprint("auth", __name__)
bcrypt = Bcrypt()

@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        if not username or not password:
            flash("All fields are required!", "danger")
            return redirect(url_for("auth.login"))

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT id, password FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        db.close()

        if user and bcrypt.check_password_hash(user[1], password):
            session["user_id"] = user[0]
            session["username"] = username
            return redirect(url_for("auth.dashboard"))
        else:
            flash("Invalid username or password", "danger")
    return render_template("login.html")





@auth_bp.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))
    return render_template("dashboard.html", username=session["username"])


@auth_bp.route("/change-password", methods=["GET", "POST"])
def change_password():
    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        old_pass = request.form["old_password"]
        new_pass = request.form["new_password"]
        if not new_pass or not old_pass:
            flash("All fields are required!", "danger")
            return redirect(url_for("auth.change_password"))

        db = get_db()
        cur = db.cursor()
        cur.execute("SELECT password FROM users WHERE id=%s", (session["user_id"],))
        user = cur.fetchone()

        if user and bcrypt.check_password_hash(user[0], old_pass):
            hashed_pw = bcrypt.generate_password_hash(new_pass).decode("utf-8")
            cur.execute("UPDATE users SET password=%s WHERE id=%s", (hashed_pw, session["user_id"]))
            db.commit()
            db.close()
            flash("Password updated successfully!", "success")
            return redirect(url_for("auth.dashboard"))
        else:
            flash("Old password incorrect", "danger")

    return render_template("change_password.html")


@auth_bp.route("/logout")
def logout():
    session.clear()
    flash("Logout successfully!", "success")
    return redirect(url_for("auth.login"))
