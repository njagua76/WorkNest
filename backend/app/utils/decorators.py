
from functools import wraps

from flask import jsonify
from flask_jwt_extended import get_jwt_identity

from app.models.user import User
from app.models.role import Role
from app.models.user_role import UserRole


def role_required(*allowed_roles):

    def decorator(function):

        @wraps(function)
        def wrapper(*args, **kwargs):

            # Get the ID of the authenticated user
            current_user_id = get_jwt_identity()

            # Confirm that the account still exists and is active
            user = User.query.filter_by(
                user_id=current_user_id
            ).first()

            if not user or not user.is_active:
                return jsonify({
                    "error": "Account is unavailable"
                }), 403

            # Find whether this user has at least one required role
            assignment = (
                UserRole.query
                .join(Role, UserRole.role_id == Role.role_id)
                .filter(
                    UserRole.user_id == user.user_id,
                    Role.role_name.in_(allowed_roles)
                )
                .first()
            )

            if not assignment:
                return jsonify({
                    "error": "You do not have permission to perform this action"
                }), 403

            return function(*args, **kwargs)

        return wrapper

    return decorator
