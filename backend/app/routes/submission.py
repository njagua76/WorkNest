
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services.submission_service import (
    create_submission,
    get_milestone_submissions,
    review_submission
)


submission_bp = Blueprint(
    "submissions",
    __name__,
    url_prefix="/api/submissions"
)


@submission_bp.route(
    "/milestone/<uuid:milestone_id>",
    methods=["POST"]
)
@jwt_required()
def submit_milestone_work(milestone_id):

    freelancer_user_id = get_jwt_identity()
    data = request.get_json(silent=True)

    try:
        submission = create_submission(
            freelancer_user_id,
            milestone_id,
            data
        )

        return jsonify({
            "message": "Work submitted successfully",
            "submission": submission
        }), 201

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({
            "error": "An unexpected error occurred while submitting work"
        }), 500


@submission_bp.route(
    "/milestone/<uuid:milestone_id>",
    methods=["GET"]
)
@jwt_required()
def get_milestone_submissions_route(milestone_id):

    user_id = get_jwt_identity()

    try:
        submissions = get_milestone_submissions(
            user_id,
            milestone_id
        )

        return jsonify({
            "submissions": submissions
        }), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except Exception:
        return jsonify({
            "error": "An unexpected error occurred while retrieving submissions"
        }), 500


@submission_bp.route(
    "/<uuid:submission_id>/review",
    methods=["PATCH"]
)
@jwt_required()
def review_submission_route(submission_id):
    client_user_id = get_jwt_identity()
    data = request.get_json(silent=True)

    try:
        result = review_submission(
            client_user_id,
            submission_id,
            data
        )

        return jsonify({
            "message": "Submission reviewed successfully",
            "review": result
        }), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({
            "error": "An unexpected error occurred while reviewing submission"
        }), 500
