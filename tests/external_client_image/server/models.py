from flask_sqlalchemy import SQLAlchemy


db = SQLAlchemy()


class MeasurementResponse(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    measurement_id = db.Column(db.String(64), unique=True, nullable=False)
    payload = db.Column(db.String(), nullable=False)
