
from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class Proposal(db.Model):
    __tablename__ = "proposals"

    proposal_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    job_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("jobs.job_id", ondelete="CASCADE"),
        nullable=False
    )

    freelancer_user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey("users.user_id", ondelete="RESTRICT"),
        nullable=False
    )

    cover_letter = db.Column(
        db.Text,
        nullable=False
    )

    proposed_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    estimated_days = db.Column(
        db.Integer
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        server_default="pending"
    )

    submitted_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    def __repr__(self):
        return f"<Proposal {self.proposal_id}>"
