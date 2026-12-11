from app.extensions import db
from app.models.role import Role
from app.models.user_role import UserRole


def assign_role_to_user(user, role_name):

    # Find the requested role
    role = Role.query.filter_by(
        role_name=role_name.lower()
    ).first()

    if not role:
        raise ValueError("Role does not exist")

    # Check whether the user already has this role
    existing_assignment = UserRole.query.filter_by(
        user_id=user.user_id,
        role_id=role.role_id
    ).first()

    if existing_assignment:
        return existing_assignment, False

    # Create a new role assignment
    assignment = UserRole(
        user_id=user.user_id,
        role_id=role.role_id
    )

    db.session.add(assignment)

    return assignment, True