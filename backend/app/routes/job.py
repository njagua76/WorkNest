
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.utils.decorators import role_required
from app.services.job_service import create_job


job_bp = Blueprint(
    "jobs",
    __name__,
    url_prefix="/api/jobs"
)


@job_bp.route("/", methods=["POST"])
@jwt_required()
@role_required("client")
def create_job_route():

    # Ensure the request contains JSON
    if not request.is_json:
        return jsonify({
            "error": "Content-Type must be application/json"
        }), 400

    # Read JSON safely
    data = request.get_json(silent=True)

    try:
        # Get the authenticated user's ID from the JWT
        current_user_id = get_jwt_identity()

        # Validate the data and create the job
        job = create_job(
            client_user_id=current_user_id,
            data=data
        )

        # Return the newly created job
        return jsonify({
            "message": "Job created successfully",
            "job": {
                "job_id": str(job.job_id),
                "client_user_id": str(job.client_user_id),
                "category_id": str(job.category_id),
                "title": job.title,
                "description": job.description,
                "budget": str(job.budget),
                "job_type": job.job_type,
                "experience_level": job.experience_level,
                "status": job.status,
                "deadline": (
                    job.deadline.isoformat()
                    if job.deadline else None
                )
            }
        }), 201

    except ValueError as error:
        return jsonify({
            "error": str(error)
        }), 400
