from flask import render_template


def register(app):

    @app.route("/privacy")
    def privacy():
        return render_template("privacy.html")