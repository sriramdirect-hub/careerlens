import hashlib
import os
import secrets
import smtplib
import ssl
from email.message import EmailMessage

from flask import flash, redirect, render_template, request, url_for
from werkzeug.security import generate_password_hash

from utils.db import get_connection

TOKEN_MINUTES = 30
MAX_REQUESTS_PER_HOUR = 5


def _hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def _send_reset_email(to_email, name, link):
    """Send the reset link by email. Works with Gmail (the default) or any other
    SMTP service, such as Brevo. Without email settings, the link is printed in
    the terminal instead, which is handy while developing."""
    username = os.getenv("MAIL_USERNAME", "").strip()
    password = os.getenv("MAIL_PASSWORD", "").replace(" ", "")

    if not username or not password:
        print("\n=== PASSWORD RESET LINK (email is not set up, so it is shown here) ===")
        print(link + "\n")
        return False

    host = os.getenv("MAIL_SERVER", "smtp.gmail.com").strip()
    sender = os.getenv("MAIL_FROM", "").strip() or username

    msg = EmailMessage()
    msg["Subject"] = "Reset your CareerLens password"
    msg["From"] = f"CareerLens <{sender}>"
    msg["To"] = to_email
    msg.set_content(
        f"Hi {name},\n\n"
        f"We received a request to reset your CareerLens password. "
        f"Click the link below to choose a new one. It works for {TOKEN_MINUTES} minutes.\n\n"
        f"{link}\n\n"
        f"If you did not ask for this, you can ignore this email. "
        f"Your password will not change."
    )
    try:
        port = int(os.getenv("MAIL_PORT", "465"))
        security = os.getenv("MAIL_SECURITY", "ssl" if port == 465 else "starttls").strip().lower()
        context = ssl.create_default_context()

        if security == "ssl":
            server = smtplib.SMTP_SSL(host, port, context=context, timeout=20)
        else:
            server = smtplib.SMTP(host, port, timeout=20)
        with server:
            if security != "ssl":
                server.starttls(context=context)
            server.login(username, password)
            server.send_message(msg)
        return True
    except Exception as error:
        print(f"Could not send the reset email: {error}")
        return False


def register(app):

    @app.route("/forgot-password", methods=["GET", "POST"])
    def forgot_password():
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()

            conn = get_connection()
            cur = conn.cursor(dictionary=True)
            try:
                cur.execute("DELETE FROM password_resets WHERE expires_at < NOW() - INTERVAL 1 DAY")
                cur.execute("SELECT id, name FROM users WHERE email = %s", (email,))
                user = cur.fetchone()

                if user:
                    cur.execute(
                        "SELECT COUNT(*) AS n FROM password_resets "
                        "WHERE user_id = %s AND created_at > NOW() - INTERVAL 1 HOUR",
                        (user["id"],),
                    )
                    if cur.fetchone()["n"] < MAX_REQUESTS_PER_HOUR:
                        token = secrets.token_urlsafe(32)
                        cur.execute(
                            "INSERT INTO password_resets (user_id, token_hash, expires_at) "
                            "VALUES (%s, %s, DATE_ADD(NOW(), INTERVAL %s MINUTE))",
                            (user["id"], _hash(token), TOKEN_MINUTES),
                        )
                        conn.commit()
                        base = (os.getenv("APP_BASE_URL") or request.host_url).rstrip("/")
                        link = base + url_for("reset_password", token=token)
                        _send_reset_email(email, user["name"], link)
                conn.commit()
            finally:
                cur.close()
                conn.close()

            # Same message whether or not the email exists, so nobody can
            # use this page to find out who has an account.
            flash("If an account exists for that email, we have sent a reset link. "
                  f"It works for {TOKEN_MINUTES} minutes.")
            return redirect(url_for("login"))
        return render_template("auth/forgot_password.html")

    @app.route("/reset-password/<token>", methods=["GET", "POST"])
    def reset_password(token):
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        try:
            cur.execute(
                "SELECT id, user_id FROM password_resets "
                "WHERE token_hash = %s AND used = 0 AND expires_at > NOW()",
                (_hash(token),),
            )
            reset = cur.fetchone()
            if not reset:
                flash("That reset link is invalid or has expired. Please request a new one.")
                return redirect(url_for("forgot_password"))

            if request.method == "POST":
                password = request.form.get("password", "")
                confirm = request.form.get("confirm", "")
                if len(password) < 6:
                    flash("Password must be at least 6 characters.")
                elif password != confirm:
                    flash("The two passwords do not match.")
                else:
                    cur.execute(
                        "UPDATE users SET password_hash = %s WHERE id = %s",
                        (generate_password_hash(password), reset["user_id"]),
                    )
                    # Every reset link for this user stops working
                    cur.execute(
                        "UPDATE password_resets SET used = 1 WHERE user_id = %s",
                        (reset["user_id"],),
                    )
                    conn.commit()
                    flash("Your password was changed. Please log in.")
                    return redirect(url_for("login"))
        finally:
            cur.close()
            conn.close()
        return render_template("auth/reset_password.html", token=token)