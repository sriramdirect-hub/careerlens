import hashlib
from functools import wraps

from flask import session, redirect, url_for, flash


def password_stamp(password_hash):
    """Changes whenever the password changes, so older logins can be ended."""
    return hashlib.sha256(password_hash.encode()).hexdigest()[:16]


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("login"))
        if not session.get("is_admin"):
            flash("This page is for admins only.")
            return redirect(url_for("dashboard"))
        return view(*args, **kwargs)
    return wrapped