from flask import flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash

from utils.auth import login_required, password_stamp
from utils.db import get_connection


def _get_user(cur):
    cur.execute(
        "SELECT id, name, email, password_hash, created_at FROM users WHERE id = %s",
        (session["user_id"],),
    )
    return cur.fetchone()


def register(app):

    @app.route("/account")
    @login_required
    def account():
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            user = _get_user(cur)
            cur.execute("SELECT COUNT(*) AS n FROM resumes WHERE user_id = %s", (session["user_id"],))
            resume_count = cur.fetchone()["n"]
            cur.execute("SELECT COUNT(*) AS n FROM user_skills WHERE user_id = %s", (session["user_id"],))
            learned_count = cur.fetchone()["n"]
        finally:
            cur.close()
            conn.close()
        if not user:
            session.clear()
            return redirect(url_for("login"))
        return render_template("account/settings.html", user=user,
                               resume_count=resume_count, learned_count=learned_count)

    @app.route("/account/profile", methods=["POST"])
    @login_required
    def account_profile():
        name = request.form.get("name", "").strip()[:100]
        if not name:
            flash("Please enter your name.")
            return redirect(url_for("account"))

        conn = get_connection()
        cur = conn.cursor()
        try:
            cur.execute("UPDATE users SET name = %s WHERE id = %s", (name, session["user_id"]))
            conn.commit()
        finally:
            cur.close()
            conn.close()
        session["name"] = name
        flash("Your name was updated.")
        return redirect(url_for("account"))

    @app.route("/account/password", methods=["POST"])
    @login_required
    def account_password():
        current = request.form.get("current", "")
        new = request.form.get("new", "")
        confirm = request.form.get("confirm", "")

        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            user = _get_user(cur)
            if not user or not check_password_hash(user["password_hash"], current):
                flash("Your current password is not correct.")
            elif len(new) < 6:
                flash("The new password must be at least 6 characters.")
            elif new != confirm:
                flash("The two new passwords do not match.")
            elif new == current:
                flash("Please choose a password different from the current one.")
            else:
                new_hash = generate_password_hash(new)
                cur.execute("UPDATE users SET password_hash = %s WHERE id = %s",
                            (new_hash, user["id"]))
                # Any unused reset links stop working
                cur.execute("UPDATE password_resets SET used = 1 WHERE user_id = %s", (user["id"],))
                conn.commit()
                session["pw"] = password_stamp(new_hash)  # stay logged in here
                flash("Your password was changed.")
        finally:
            cur.close()
            conn.close()
        return redirect(url_for("account"))

    @app.route("/account/delete", methods=["POST"])
    @login_required
    def account_delete():
        password = request.form.get("password", "")
        confirm = request.form.get("confirm", "").strip()

        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            user = _get_user(cur)
            if not user or not check_password_hash(user["password_hash"], password):
                flash("Your password is not correct, so nothing was deleted.")
                return redirect(url_for("account"))
            if confirm != "DELETE":
                flash("Type DELETE in capital letters to confirm, so nothing was deleted.")
                return redirect(url_for("account"))

            # Resumes, skills, learned skills and reset links are removed with the user
            cur.execute("DELETE FROM users WHERE id = %s", (user["id"],))
            conn.commit()
        finally:
            cur.close()
            conn.close()

        session.clear()
        flash("Your account and all of its data were deleted.")
        return redirect(url_for("login"))