
from flask import Blueprint, request, jsonify
from werkzeug.security import (
    generate_password_hash,
    check_password_hash
)
from flask_jwt_extended import (
    create_access_token,
    jwt_required,
    get_jwt_identity
)
from sqlalchemy.exc import IntegrityError

from app.extensions import db
from app.models.user import User
from app.models.user_role import UserRole
from app.services.role_service import assign_role_to_user


auth_bp = Blueprint("auth", __name__, url_prefix="/api/auth")


# ---------------------------------
# USER REGISTRATION
# ---------------------------------

@auth_bp.route("/register", methods=["POST"])
def register():

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must contain JSON"
        }), 400

    username = data.get("username", "")
    email = data.get("email", "")
    password = data.get("password", "")
    requested_roles = data.get("roles", [])

    # Validate input types before processing
    if not isinstance(username, str) or not isinstance(email, str):
        return jsonify({
            "error": "Username and email must be text"
        }), 400

    if not isinstance(password, str):
        return jsonify({
            "error": "Password must be text"
        }), 400

    username = username.strip()
    email = email.strip().lower()

    # Validate required fields
    if not username or not email or not password:
        return jsonify({
            "error": "Username, email and password are required"
        }), 400

    if len(password) < 8:
        return jsonify({
            "error": "Password must contain at least 8 characters"
        }), 400

    # Validate requested roles
    if not isinstance(requested_roles, list) or not requested_roles:
        return jsonify({
            "error": "At least one role must be selected"
        }), 400

    if not all(
        isinstance(role, str) and role.strip()
        for role in requested_roles
    ):
        return jsonify({
            "error": "Invalid role selection"
        }), 400

    requested_roles = [
        role.strip().lower()
        for role in requested_roles
    ]

    # Prevent duplicate role selections
    if len(requested_roles) != len(set(requested_roles)):
        return jsonify({
            "error": "Duplicate roles are not allowed"
        }), 400

    # Only client and freelancer can self-register
    allowed_roles = {"client", "freelancer"}

    if not set(requested_roles).issubset(allowed_roles):
        return jsonify({
            "error": "Invalid role selection. Admin access cannot be self-assigned."
        }), 403

    # Check for existing email
    existing_user = User.query.filter_by(email=email).first()

    if existing_user:
        return jsonify({
            "error": "Email already registered"
        }), 409

    hashed_password = generate_password_hash(password)

    new_user = User(
        username=username,
        email=email,
        password_hash=hashed_password
    )

    try:
        db.session.add(new_user)

        # Save the user within the current transaction
        # so its generated UUID becomes available
        db.session.flush()

        # Assign all requested roles
        for role_name in requested_roles:
            assign_role_to_user(new_user, role_name)

        # Commit user and role assignments together
        db.session.commit()

        return jsonify({
            "message": "User registered successfully",
            "user": {
                "user_id": str(new_user.user_id),
                "username": new_user.username,
                "email": new_user.email,
                "roles": requested_roles
            }
        }), 201

    except ValueError as error:
        db.session.rollback()
        return jsonify({
            "error": str(error)
        }), 400

    except IntegrityError:
        db.session.rollback()
        return jsonify({
            "error": "A database conflict occurred"
        }), 409

    except Exception:
        db.session.rollback()
        return jsonify({
            "error": "An unexpected error occurred"
        }), 500


# ---------------------------------
# USER LOGIN
# ---------------------------------

@auth_bp.route("/login", methods=["POST"])
def login():

    data = request.get_json()

    if not isinstance(data, dict):
        return jsonify({
            "error": "Request body must contain JSON"
        }), 400

    email = data.get("email", "")
    password = data.get("password", "")

    if not isinstance(email, str) or not isinstance(password, str):
        return jsonify({
            "error": "Email and password must be text"
        }), 400

    email = email.strip().lower()

    if not email or not password:
        return jsonify({
            "error": "Email and password are required"
        }), 400

    user = User.query.filter_by(email=email).first()

    if not user or not check_password_hash(
        user.password_hash,
        password
    ):
        return jsonify({
            "error": "Invalid email or password"
        }), 401

    if not user.is_active:
        return jsonify({
            "error": "This account has been deactivated"
        }), 403

    # Retrieve the user's assigned roles
    assignments = UserRole.query.filter_by(
        user_id=user.user_id
    ).all()

    user_roles = [
        assignment.role.role_name
        for assignment in assignments
    ]

    access_token = create_access_token(
        identity=str(user.user_id)
    )

    return jsonify({
        "message": "Login successful",
        "access_token": access_token,
        "user": {
            "user_id": str(user.user_id),
            "username": user.username,
            "email": user.email,
            "roles": user_roles
        }
    }), 200


# ---------------------------------
# GET AUTHENTICATED USER
# ---------------------------------

@auth_bp.route("/me", methods=["GET"])
@jwt_required()
def get_current_user():

    current_user_id = get_jwt_identity()

    user = User.query.filter_by(
        user_id=current_user_id
    ).first()

    if not user:
        return jsonify({
            "error": "User not found"
        }), 404

    if not user.is_active:
        return jsonify({
            "error": "This account has been deactivated"
        }), 403

    assignments = UserRole.query.filter_by(
        user_id=user.user_id
    ).all()

    user_roles = [
        assignment.role.role_name
        for assignment in assignments
    ]

    return jsonify({
        "message": "Authenticated successfully",
        "user": {
            "user_id": str(user.user_id),
            "username": user.username,
            "email": user.email,
            "roles": user_roles
        }
    }), 200

