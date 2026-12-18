
from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class Milestone(db.Model):
    __tablename__ = "milestones"

    milestone_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    contract_id = db.Column(
        UUID(as_uuid=True),
        db.ForeignKey(
            "contracts.contract_id",
            ondelete="RESTRICT",
            name="milestones_contract_id_fkey"
        ),
        nullable=False
    )

    title = db.Column(db.String(200), nullable=False)

    description = db.Column(db.Text, nullable=True)

    amount = db.Column(db.Numeric(12, 2), nullable=False)

    due_date = db.Column(db.Date, nullable=True)

    status = db.Column(
        db.String(30),
        nullable=False,
        server_default=db.text("'pending'")
    )

    created_at = db.Column(
        db.DateTime(timezone=True),
        nullable=True,
        server_default=db.text("CURRENT_TIMESTAMP")
    )

    def __repr__(self):
        return f"<Milestone {self.title}>"
