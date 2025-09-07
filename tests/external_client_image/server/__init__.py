import os
from flask import Flask


def create_app(test_config=None):
    basedir = os.path.abspath(os.path.dirname(__file__))

    app = Flask(__name__)
    app.debug = True
    app.testing = True
    app.secret_key = "testing"
    # app.config["JSONIFY_PRETTYPRINT_REGULAR"] = True
    app.config.update(
        {
            "JSONIFY_PRETTYPRINT_REGULAR": True,
            "SQLALCHEMY_TRACK_MODIFICATIONS": False,
            "SQLALCHEMY_DATABASE_URI": "sqlite:///"
            + os.path.join(basedir, "measurement_callback_test.db"),
        }
    )

    return app
