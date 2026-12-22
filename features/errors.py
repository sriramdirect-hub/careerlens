from flask import render_template


def _page(code, title, message):
    return render_template("errors/error.html", code=code, title=title, message=message), code


def register(app):

    @app.errorhandler(404)
    def not_found(error):
        return _page(404, "Page not found",
                     "We could not find the page you were looking for. "
                     "The link may be wrong, or the page may have moved.")

    @app.errorhandler(413)
    def too_large(error):
        return _page(413, "That file is too large",
                     "Resumes must be PDF files smaller than 5 MB. "
                     "Please choose a smaller file and try again.")

    @app.errorhandler(500)
    def server_error(error):
        return _page(500, "Something went wrong",
                     "Sorry, something broke on our side. Please try again in a moment. "
                     "If it keeps happening, tell the site owner.")