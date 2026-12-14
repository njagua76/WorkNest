
from decimal import Decimal, InvalidOperation

from app.extensions import db
from app.models.proposal import Proposal
from app.models.job import Job
from app.models.user import User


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
