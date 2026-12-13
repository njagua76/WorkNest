
from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class Job(db.Model):
    __tablename__ = "jobs"

    job_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    client_user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=False
    )

    category_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("categories.category_id", ondelete="RESTRICT"),
        nullable=False
    )

    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)

    budget = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    job_type = db.Column(db.String(20), nullable=False)
    experience_level = db.Column(db.String(50))

    status = db.Column(
        db.String(20),
        nullable=False,
        server_default="open"
    )

    deadline = db.Column(db.Date)

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    updated_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    def __repr__(self):
        return f"<Job {self.title}>"
