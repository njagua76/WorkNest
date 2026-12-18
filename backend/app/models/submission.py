
from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class Submission(db.Model):
    __tablename__ = "submissions"

    submission_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    milestone_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "milestones.milestone_id",
            ondelete="RESTRICT",
            name="submissions_milestone_id_fkey"
        ),
        nullable=False
    )

    freelancer_user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "users.user_id",
            ondelete="RESTRICT",
            name="submissions_freelancer_user_id_fkey"
        ),
        nullable=False
    )

    submission_url = db.Column(db.Text, nullable=True)

    submission_notes = db.Column(db.Text, nullable=True)

    status = db.Column(
        db.String(30),
        nullable=False,
        server_default=db.text("'submitted'")
    )

    submitted_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True,
        server_default=db.text("CURRENT_TIMESTAMP")
    )

    reviewed_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True
    )

    def __repr__(self):
        return f"<Submission {self.submission_id}>"
