
from decimal import Decimal, InvalidOperation

from app.extensions import db
from app.models.proposal import Proposal
from app.models.job import Job
from app.models.user import User
from app.models.contract import Contract


def validate_proposal_data(data):
    """Validate and clean the data submitted for a proposal."""

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")

    job_id = data.get("job_id")
    cover_letter = data.get("cover_letter")
    proposed_amount = data.get("proposed_amount")
    estimated_days = data.get("estimated_days")

    if not job_id:
        raise ValueError("Job ID is required")

    if not isinstance(cover_letter, str) or not cover_letter.strip():
        raise ValueError("Cover letter is required")

    try:
        amount = Decimal(str(proposed_amount))
    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Proposed amount must be a valid number")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Proposed amount must be greater than zero")

    if estimated_days is not None:
        if isinstance(estimated_days, bool):
            raise ValueError("Estimated days must be a positive whole number")

        try:
            days = int(estimated_days)
        except (TypeError, ValueError):
            raise ValueError("Estimated days must be a positive whole number")

        if str(days) != str(estimated_days) or days <= 0:
            raise ValueError("Estimated days must be a positive whole number")
    else:
        days = None

    return {
        "job_id": job_id,
        "cover_letter": cover_letter.strip(),
        "proposed_amount": amount,
        "estimated_days": days
    }


def submit_proposal(freelancer_user_id, data):
    """Create a proposal after validating the freelancer and job."""

    cleaned_data = validate_proposal_data(data)

    # Check that the freelancer exists and is active.
    freelancer = db.session.get(User, freelancer_user_id)

    if not freelancer or not freelancer.is_active:
        raise LookupError("Freelancer account not found or inactive")

    # Check that the job exists.
    job = db.session.get(Job, cleaned_data["job_id"])

    if not job:
        raise LookupError("Job not found")

    # Only open jobs can receive proposals.
    if job.status != "open":
        raise ValueError("This job is not open for proposals")

    # Prevent applying to your own job.
    if str(job.client_user_id) == str(freelancer_user_id):
        raise ValueError("You cannot submit a proposal for your own job")

    # Prevent duplicate proposals.
    existing_proposal = Proposal.query.filter_by(
        job_id=job.job_id,
        freelancer_user_id=freelancer_user_id
    ).first()

    if existing_proposal:
        raise ValueError("You have already submitted a proposal for this job")

    proposal = Proposal(
        job_id=job.job_id,
        freelancer_user_id=freelancer_user_id,
        cover_letter=cleaned_data["cover_letter"],
        proposed_amount=cleaned_data["proposed_amount"],
        estimated_days=cleaned_data["estimated_days"]
    )

    try:
        db.session.add(proposal)
        db.session.commit()
        return proposal

    except Exception:
        db.session.rollback()
        raise


def get_proposals_for_job(client_user_id, job_id):
    """Retrieve proposals for a job owned by the requesting client."""

    # 1. Find the job.
    job = db.session.get(Job, job_id)

    if not job:
        raise LookupError("Job not found")

    # 2. Verify job ownership.
    if str(job.client_user_id) != str(client_user_id):
        raise PermissionError(
        "You can only view proposals for your own jobs"
    )

    # 3. Retrieve proposals and their freelancers.
    proposals = (
        db.session.query(Proposal, User.username)
        .join(User, Proposal.freelancer_user_id == User.user_id)
        .filter(Proposal.job_id == job_id)
        .order_by(Proposal.submitted_at.desc())
        .all()
    )

    # 4. Format the results.
    results = []

    for proposal, username in proposals:
        results.append({
            "proposal_id": str(proposal.proposal_id),
            "job_id": str(proposal.job_id),
            "freelancer_user_id": str(proposal.freelancer_user_id),
            "freelancer_username": username,
            "cover_letter": proposal.cover_letter,
            "proposed_amount": str(proposal.proposed_amount),
            "estimated_days": proposal.estimated_days,
            "status": proposal.status,
            "submitted_at": (
                proposal.submitted_at.isoformat()
                if proposal.submitted_at else None
            )
        })

    return results


def accept_proposal(client_user_id, proposal_id):
    """Accept a proposal and create its contract atomically."""

    try:
        # 1. Find the proposal so we can identify its job.
        initial_proposal = db.session.get(Proposal, proposal_id)

        if not initial_proposal:
            raise LookupError("Proposal not found")

        # 2. Lock the job row to prevent two proposals
        # for the same job being accepted concurrently.
        job = (
            db.session.query(Job)
            .filter_by(job_id=initial_proposal.job_id)
            .with_for_update()
            .first()
        )

        if not job:
            raise LookupError("Job not found")

        # 3. Verify that the requesting client owns the job.
        if str(job.client_user_id) != str(client_user_id):
            raise PermissionError(
                "You can only accept proposals for your own jobs"
            )

        # 4. Reload and lock the proposal.
        proposal = (
            db.session.query(Proposal)
            .filter_by(proposal_id=proposal_id)
            .with_for_update()
            .populate_existing()
            .first()
        )

        if not proposal:
            raise LookupError("Proposal not found")

        # 5. Ensure the proposal belongs to this job.
        if proposal.job_id != job.job_id:
            raise ValueError("Proposal does not belong to this job")

        # 6. Only pending proposals can be accepted.
        if proposal.status != "pending":
            raise ValueError("Only pending proposals can be accepted")

        # 7. Only open jobs can be assigned.
        if job.status != "open":
            raise ValueError("This job is no longer open")

        # 8. Prevent another contract from being created for this job.
        existing_contract = Contract.query.filter_by(
            job_id=job.job_id
        ).first()

        if existing_contract:
            raise ValueError("A contract already exists for this job")

        # 9. Create the contract.
        contract = Contract(
            proposal_id=proposal.proposal_id,
            job_id=job.job_id,
            client_user_id=job.client_user_id,
            freelancer_user_id=proposal.freelancer_user_id,
            agreed_amount=proposal.proposed_amount,
            status="active"
        )

        db.session.add(contract)

        # 10. Accept the selected proposal.
        proposal.status = "accepted"

        # 11. Reject all other pending proposals for this job.
        (
            Proposal.query
            .filter(
                Proposal.job_id == job.job_id,
                Proposal.proposal_id != proposal.proposal_id,
                Proposal.status == "pending"
            )
            .update(
                {"status": "rejected"},
                synchronize_session=False
            )
        )

        # 12. Mark the job as assigned.
        job.status = "assigned"

        # 13. Save all changes together.
        db.session.commit()

        return contract

    except Exception:
        db.session.rollback()
        raise

def reject_proposal(client_user_id, proposal_id):
    """Reject a pending proposal belonging to the client's job."""

    try:
        # 1. Find the proposal.
        initial_proposal = db.session.get(Proposal, proposal_id)

        if not initial_proposal:
            raise LookupError("Proposal not found")

        # 2. Lock the job row.
        job = (
            db.session.query(Job)
            .filter_by(job_id=initial_proposal.job_id)
            .with_for_update()
            .first()
        )

        if not job:
            raise LookupError("Job not found")

        # 3. Verify job ownership.
        if str(job.client_user_id) != str(client_user_id):
            raise PermissionError(
                "You can only reject proposals for your own jobs"
            )

        # 4. Lock and reload the proposal.
        proposal = (
            db.session.query(Proposal)
            .filter_by(proposal_id=proposal_id)
            .with_for_update()
            .populate_existing()
            .first()
        )

        if not proposal:
            raise LookupError("Proposal not found")

        # 5. Only pending proposals can be rejected.
        if proposal.status != "pending":
            raise ValueError(
                "Only pending proposals can be rejected"
            )

        # 6. The job must still be open.
        if job.status != "open":
            raise ValueError(
                "Proposals can only be rejected for open jobs"
            )

        # 7. Update the proposal.
        proposal.status = "rejected"

        # 8. Save the change.
        db.session.commit()

        return proposal

    except Exception:
        db.session.rollback()
        raise
