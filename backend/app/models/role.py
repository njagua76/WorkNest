
from app.extensions import db


class Role(db.Model):
    __tablename__ = "roles"

    role_id = db.Column(
        db.UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    role_name = db.Column(
        db.String(50),
        unique=True,
        nullable=False
    )

    description = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    def __repr__(self):
        return f"<Role {self.role_name}>"
