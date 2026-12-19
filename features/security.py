import os
import re

from flask import flash, redirect, request, url_for
from flask_wtf.csrf import CSRFError, CSRFProtect, generate_csrf
from werkzeug.middleware.proxy_fix import ProxyFix

# Matches every <form ... method="post" ...> tag in a page
FORM_RE = re.compile(r'(<form\b[^>]*\bmethod\s*=\s*["\']post["\'][^>]*>)', re.IGNORECASE)


def register(app):
    # A form token stays valid for 8 hours
    app.config.setdefault("WTF_CSRF_TIME_LIMIT", 8 * 60 * 60)
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
    app.config.setdefault("SESSION_COOKIE_HTTPONLY", True)

    # On a real website (set PRODUCTION=true): trust the host's HTTPS proxy and
    # only send the login cookie over HTTPS.
    if os.getenv("PRODUCTION", "").strip().lower() in ("1", "true", "yes"):
        app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1, x_proto=1, x_host=1)
        app.config["SESSION_COOKIE_SECURE"] = True

    CSRFProtect(app)  # rejects every POST that has no valid token

    @app.errorhandler(CSRFError)
    def handle_csrf_error(error):
        flash("Your session expired or the form was not valid. Please try again.")
        return redirect(request.referrer or url_for("login"))

    @app.after_request
    def add_csrf_tokens(response):
        """Put a hidden security token into every POST form on every page."""
        if response.mimetype == "text/html" and not response.direct_passthrough:
            html = response.get_data(as_text=True)
            if "<form" in html.lower():
                field = f'<input type="hidden" name="csrf_token" value="{generate_csrf()}">'
                response.set_data(FORM_RE.sub(lambda m: m.group(1) + field, html))
        return response