
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.utils.decorators import role_required
from app.services.job_service import create_job, get_open_jobs


job_bp = Blueprint(
    "jobs",
    __name__,
    url_prefix="/api/jobs"
)


# CREATE A JOB
@job_bp.route("/", methods=["POST"])
@jwt_required()
@role_required("client")
def create_job_route():

    if not request.is_json:
        return jsonify({
            "error": "Content-Type must be application/json"
        }), 400

    data = request.get_json(silent=True)

    try:
        current_user_id = get_jwt_identity()

        job = create_job(
            client_user_id=current_user_id,
            data=data
        )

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


# GET ALL OPEN JOBS
@job_bp.route("/", methods=["GET"])
def get_jobs_route():

    jobs = get_open_jobs()

    return jsonify({
        "message": "Open jobs retrieved successfully",
        "total": len(jobs),
        "jobs": [
            {
                "job_id": str(job.job_id),
                "title": job.title,
                "description": job.description,
                "category": category_name,
                "budget": str(job.budget),
                "job_type": job.job_type,
                "experience_level": job.experience_level,
                "status": job.status,
                "deadline": (
                    job.deadline.isoformat()
                    if job.deadline else None
                ),
                "created_at": (
                    job.created_at.isoformat()
                    if job.created_at else None
                )
            }
            for job, category_name in jobs
        ]
    }), 200
