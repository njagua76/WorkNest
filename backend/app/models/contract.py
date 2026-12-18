
from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class Contract(db.Model):
    __tablename__ = "contracts"

    contract_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    proposal_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "proposals.proposal_id",
            ondelete="RESTRICT",
            name="contracts_proposal_id_fkey"
        ),
        nullable=False
    )

    job_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "jobs.job_id",
            ondelete="RESTRICT",
            name="contracts_job_id_fkey"
        ),
        nullable=False
    )

    client_user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "users.user_id",
            ondelete="RESTRICT",
            name="contracts_client_user_id_fkey"
        ),
        nullable=False
    )

    freelancer_user_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "users.user_id",
            ondelete="RESTRICT",
            name="contracts_freelancer_user_id_fkey"
        ),
        nullable=False
    )

    agreed_amount = db.Column(
        db.Numeric(12, 2),
        nullable=False
    )

    status = db.Column(
        db.String(30),
        nullable=False,
        server_default=db.text("'active'")
    )

    start_date = db.Column(db.Date, nullable=True)
    end_date = db.Column(db.Date, nullable=True)

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True,
        server_default=db.text("CURRENT_TIMESTAMP")
    )

    __table_args__ = (
        db.CheckConstraint(
            "agreed_amount >= 0",
            name="contracts_agreed_amount_check"
        ),
        db.CheckConstraint(
            "status IN ('active', 'submitted', 'completed', 'cancelled')",
            name="contracts_status_check"
        ),
        db.UniqueConstraint(
            "proposal_id",
            name="contracts_proposal_id_key"
        ),
    )

    def __repr__(self):
        return f"<Contract {self.contract_id}>"
