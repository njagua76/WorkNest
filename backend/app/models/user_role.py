from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class UserRole(db.Model):
    __tablename__ = "user_roles"

    user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("users.user_id", ondelete="CASCADE"),
        primary_key=True
    )

    role_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("roles.role_id", ondelete="RESTRICT"),
        primary_key=True
    )

    assigned_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    role = db.relationship(
    "Role",
    backref="user_assignments"
)