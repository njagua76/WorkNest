
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity

from app.services.contract_service import (
    get_user_contracts,
    get_contract_details
)


contract_bp = Blueprint(
    "contracts",
    __name__,
    url_prefix="/api/contracts"
)


@contract_bp.route("/", methods=["GET"])
@jwt_required()
def get_my_contracts():
    user_id = get_jwt_identity()

    contracts = get_user_contracts(user_id)

    return jsonify({
        "message": "Contracts retrieved successfully",
        "count": len(contracts),
        "contracts": contracts
    }), 200


@contract_bp.route("/<uuid:contract_id>", methods=["GET"])
@jwt_required()
def get_single_contract(contract_id):
    user_id = get_jwt_identity()

    try:
        contract = get_contract_details(user_id, contract_id)

        return jsonify({
            "message": "Contract retrieved successfully",
            "contract": contract
        }), 200

    except LookupError as error:
        return jsonify({"error": str(error)}), 404

    except PermissionError as error:
        return jsonify({"error": str(error)}), 403
