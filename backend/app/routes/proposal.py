
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services.proposal_service import (
    submit_proposal,
    get_proposals_for_job,
    accept_proposal,
    reject_proposal)
from app.utils.decorators import role_required


proposal_bp = Blueprint("proposal", __name__, url_prefix="/api/proposals")


@proposal_bp.route("/", methods=["POST"])
@jwt_required()
@role_required("freelancer")
def create_proposal():

    freelancer_user_id = get_jwt_identity()
    data = request.get_json()

    if not data:
        return jsonify({"error": "Request body is required"}), 400

    try:
        proposal = submit_proposal(freelancer_user_id, data)

        return jsonify({
            "message": "Proposal submitted successfully",
            "proposal": {
                "proposal_id": str(proposal.proposal_id),
                "job_id": str(proposal.job_id),
                "freelancer_user_id": str(proposal.freelancer_user_id),
                "cover_letter": proposal.cover_letter,
                "proposed_amount": str(proposal.proposed_amount),
                "estimated_days": proposal.estimated_days,
                "status": proposal.status,
                "submitted_at": proposal.submitted_at.isoformat()
            }
        }), 201

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except LookupError as error:
        return jsonify({"error": str(error)}), 404


@proposal_bp.route("/job/<uuid:job_id>", methods=["GET"])
@jwt_required()
@role_required("client")
def get_job_proposals(job_id):

    client_user_id = get_jwt_identity()

    try:
        proposals = get_proposals_for_job(
            client_user_id,
            job_id
        )

        return jsonify({
            "message": "Proposals retrieved successfully",
            "count": len(proposals),
            "proposals": proposals
        }), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403


@proposal_bp.route("/<uuid:proposal_id>/accept", methods=["PATCH"])
@jwt_required()
@role_required("client")
def accept_job_proposal(proposal_id):

    client_user_id = get_jwt_identity()

    try:
        contract = accept_proposal(
            client_user_id,
            proposal_id
        )

        return jsonify({
            "message": "Proposal accepted and contract created successfully",
            "contract": {
                "contract_id": str(contract.contract_id),
                "proposal_id": str(contract.proposal_id),
                "job_id": str(contract.job_id),
                "client_user_id": str(contract.client_user_id),
                "freelancer_user_id": str(contract.freelancer_user_id),
                "agreed_amount": str(contract.agreed_amount),
                "status": contract.status,
                "start_date": (
                    contract.start_date.isoformat()
                    if contract.start_date else None
                ),
                "end_date": (
                    contract.end_date.isoformat()
                    if contract.end_date else None
                ),
                "created_at": (
                    contract.created_at.isoformat()
                    if contract.created_at else None
                )
            }
        }), 201

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except ValueError as error:
        return jsonify({"error": str(error)}), 400


@proposal_bp.route("/<uuid:proposal_id>/reject", methods=["PATCH"])
@jwt_required()
@role_required("client")
def reject_job_proposal(proposal_id):

    client_user_id = get_jwt_identity()

    try:
        proposal = reject_proposal(
            client_user_id,
            proposal_id
        )

        return jsonify({
            "message": "Proposal rejected successfully",
            "proposal": {
                "proposal_id": str(proposal.proposal_id),
                "job_id": str(proposal.job_id),
                "freelancer_user_id": str(
                    proposal.freelancer_user_id
                ),
                "proposed_amount": str(
                    proposal.proposed_amount
                ),
                "status": proposal.status
            }
        }), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except ValueError as error:
        return jsonify({"error": str(error)}), 400
