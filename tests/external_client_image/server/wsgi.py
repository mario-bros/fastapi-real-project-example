# {{baseUrl}}:5010/client_simulation/measurement_callback

# {{baseUrl}}:5010/client_simulation/measurement/f6c3aa10-aceb-439c-95da-2287ad2e0a56

from flask import jsonify, request, json
from webargs import fields, validate
from webargs.flaskparser import parser, abort, use_kwargs
from marshmallow import Schema
from marshmallow.utils import RAISE

from server import create_app
from .models import db, MeasurementResponse


app = create_app()
app.app_context().push()

db.init_app(app)
db.drop_all()
db.create_all()


@app.route("/client_simulation")
def ok_response():
    return jsonify(status="ok")


@app.route("/client_simulation/measurement/<measurement_id>")
def measurement_profile(measurement_id):
    measurementData = MeasurementResponse.query.filter_by(
        measurement_id=measurement_id
    ).first()

    if not bool(measurementData):
        return jsonify(data=f"measurement id not found")
    else:
        payload = json.loads(measurementData.payload)
        # app.logger.info("%s payload type", type(payload))
        # payload = payload.replace("\\", "")

        # return jsonify(data=payload)
        return jsonify(payload)


@app.route("/client_simulation/measurement_callback", methods=["POST"])
@parser.use_args(
    {
        "data": fields.Nested(
            {
                "risk_data": fields.Nested(
                    {
                        "current_level": fields.Integer(
                            required=True,
                        ),
                        "insights": fields.String(
                            required=False,
                        ),
                        "tips": fields.List(
                            fields.String(),
                            required=False,
                        ),
                        "measurement_id": fields.String(required=False),
                        "start_time": fields.String(
                            required=False,
                        ),
                        "end_time": fields.String(
                            required=False,
                        ),
                    }
                ),
                "measurement_data": fields.Nested(
                    {
                        "measurement_id": fields.String(required=True),
                        "user_id": fields.Integer(
                            required=True,
                            strict=True,
                        ),
                        "start_time": fields.String(
                            required=True,
                        ),
                        "end_time": fields.String(
                            required=True,
                        ),
                        "model_no": fields.String(required=True),
                        "bg_classification": fields.String(
                            required=True,
                        ),
                        "probability": fields.Decimal(required=True),
                        "fasting": fields.Boolean(required=True),
                        "within_2hrs_meal": fields.Boolean(required=False),
                        "completed_progress": fields.Boolean(required=False),
                    }
                ),
            }
        ),
        "status": fields.Nested(
            {
                "message": fields.String(
                    required=True,
                ),
                "success": fields.Boolean(required=False),
            }
        ),
        "request_metadata": fields.Nested(
            Schema.from_dict(
                {
                    "attempts": fields.Integer(
                        required=True,
                    ),
                    "sent_at": fields.String(
                        required=True,
                    ),
                }
            ),
        ),
    },
    location="json",
    unknown=RAISE,
)
def receive_measurement_callback(*args):
    app.logger.info("%s hit successfully", type(args))
    jsonStr = json.dumps(args[0])
    app.logger.info("%s after jsonify", jsonStr)
    # printing the resultant JSON string
    jsonDict = json.loads(jsonStr)

    app.logger.info("%s after stringify", jsonDict)
    measurement_id = jsonDict["data"]["measurement_data"]["measurement_id"]

    try:
        measurement = MeasurementResponse(
            measurement_id=measurement_id, payload=jsonStr
        )
        db.session.add(measurement)
        db.session.commit()
    except:
        db.session.rollback()
        raise
    finally:
        db.session.close()

    return jsonify(client_simulation_response=args)


@parser.error_handler
def handle_request_parsing_error(err, req, schema, *, error_status_code, error_headers):
    """webargs error handler that uses Flask-RESTful's abort function to return
    a JSON error response to the client.
    """
    abort(error_status_code, errors=err.messages)


if __name__ == "__main__":
    app.run()
