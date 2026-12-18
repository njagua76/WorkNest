
from flask import Blueprint, jsonify, request
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services.milestone_service import(
    create_milestone,
    get_contract_milestones)


milestone_bp = Blueprint(
    "milestones",
    __name__,
    url_prefix="/api/milestones"
)


@milestone_bp.route("/contract/<uuid:contract_id>", methods=["POST"])
@jwt_required()
def create_contract_milestone(contract_id):
    client_user_id = get_jwt_identity()
    data = request.get_json(silent=True)

    try:
        milestone = create_milestone(
            client_user_id,
            contract_id,
            data
        )

        return jsonify({
            "message": "Milestone created successfully",
            "milestone": milestone
        }), 201

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except ValueError as error:
        return jsonify({"error": str(error)}), 400

    except Exception:
        return jsonify({
            "error": "An unexpected error occurred while creating the milestone"
        }), 500


@milestone_bp.route("/contract/<uuid:contract_id>", methods=["GET"])
@jwt_required()
def get_contract_milestones_route(contract_id):
    user_id = get_jwt_identity()

    try:
        milestones = get_contract_milestones(
            user_id,
            contract_id
        )

        return jsonify({
            "milestones": milestones
        }), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403

    except Exception:
        return jsonify({
            "error": "An unexpected error occurred while retrieving milestones"
        }), 500
