from datetime import datetime, timezone
from app.extensions import db
from app.models.submission import Submission
from app.models.milestone import Milestone
from app.models.contract import Contract


def validate_submission_data(data):
    """
    Validate freelancer submission details.
    """

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")

    submission_url = data.get("submission_url")
    submission_notes = data.get("submission_notes")

    if submission_url is not None:
        if not isinstance(submission_url, str):
            raise ValueError("Submission URL must be text")

        submission_url = submission_url.strip()

    if submission_notes is not None:
        if not isinstance(submission_notes, str):
            raise ValueError("Submission notes must be text")

        submission_notes = submission_notes.strip()

    if not submission_url and not submission_notes:
        raise ValueError(
            "Provide a submission URL or submission notes"
        )

    return {
        "submission_url": submission_url or None,
        "submission_notes": submission_notes or None
    }


def create_submission(freelancer_user_id, milestone_id, data):
    """
    Create a submission for a milestone.

    Only the freelancer assigned to the contract can submit work.
    """

    cleaned_data = validate_submission_data(data)

    try:
        milestone = Milestone.query.filter_by(
            milestone_id=milestone_id
        ).with_for_update().first()

        if not milestone:
            raise LookupError("Milestone not found")

        contract = Contract.query.filter_by(
            contract_id=milestone.contract_id
        ).first()

        if not contract:
            raise LookupError("Contract not found")

        # Verify that this freelancer owns the contract.
        if str(contract.freelancer_user_id) != str(freelancer_user_id):
            raise PermissionError(
                "Only the assigned freelancer can submit work"
            )

        if contract.status != "active":
            raise ValueError(
                "Submissions are only allowed for active contracts"
            )

        if milestone.status not in ("pending", "in_progress"):
            raise ValueError(
                "This milestone is not accepting submissions"
            )

        submission = Submission(
            milestone_id=milestone.milestone_id,
            freelancer_user_id=freelancer_user_id,
            submission_url=cleaned_data["submission_url"],
            submission_notes=cleaned_data["submission_notes"]
        )

        db.session.add(submission)

        # Mark the milestone as submitted.
        milestone.status = "submitted"

        db.session.commit()

        return {
            "submission_id": str(submission.submission_id),
            "milestone_id": str(submission.milestone_id),
            "freelancer_user_id": str(submission.freelancer_user_id),
            "submission_url": submission.submission_url,
            "submission_notes": submission.submission_notes,
            "status": submission.status,
            "submitted_at": (
                submission.submitted_at.isoformat()
                if submission.submitted_at else None
            ),
            "reviewed_at": None
        }

    except (LookupError, PermissionError, ValueError):
        db.session.rollback()
        raise

    except Exception:
        db.session.rollback()
        raise


def get_milestone_submissions(user_id, milestone_id):
    """
    Retrieve submissions for a milestone.

    Only the contract's client and freelancer can view them.
    """

    milestone = Milestone.query.filter_by(
        milestone_id=milestone_id
    ).first()

    if not milestone:
        raise LookupError("Milestone not found")

    contract = Contract.query.filter_by(
        contract_id=milestone.contract_id
    ).first()

    if not contract:
        raise LookupError("Contract not found")

    # Both parties to the contract can view submissions.
    if (
        str(contract.client_user_id) != str(user_id)
        and str(contract.freelancer_user_id) != str(user_id)
    ):
        raise PermissionError(
            "You are not authorized to view these submissions"
        )

    submissions = (
        Submission.query
        .filter_by(milestone_id=milestone.milestone_id)
        .order_by(Submission.submitted_at.asc())
        .all()
    )

    return [
        {
            "submission_id": str(submission.submission_id),
            "milestone_id": str(submission.milestone_id),
            "freelancer_user_id": str(submission.freelancer_user_id),
            "submission_url": submission.submission_url,
            "submission_notes": submission.submission_notes,
            "status": submission.status,
            "submitted_at": (
                submission.submitted_at.isoformat()
                if submission.submitted_at else None
            ),
            "reviewed_at": (
                submission.reviewed_at.isoformat()
                if submission.reviewed_at else None
            )
        }
        for submission in submissions
    ]


def review_submission(client_user_id, submission_id, data):
    """
    Allow the contract's client to approve, reject,
    or request revisions for a freelancer submission.
    """

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")

    action = data.get("action")

    allowed_actions = {
        "approve": ("approved", "approved"),
        "reject": ("rejected", "rejected"),
        "request_revision": ("revision_requested", "in_progress")
    }

    if action not in allowed_actions:
        raise ValueError(
            "Action must be approve, reject, or request_revision"
        )

    submission_status, milestone_status = allowed_actions[action]

    try:
        submission = Submission.query.filter_by(
            submission_id=submission_id
        ).with_for_update().first()

        if not submission:
            raise LookupError("Submission not found")

        milestone = Milestone.query.filter_by(
            milestone_id=submission.milestone_id
        ).with_for_update().first()

        if not milestone:
            raise LookupError("Milestone not found")

        contract = Contract.query.filter_by(
            contract_id=milestone.contract_id
        ).first()

        if not contract:
            raise LookupError("Contract not found")

        # Only the client who owns the contract can review.
        if str(contract.client_user_id) != str(client_user_id):
            raise PermissionError(
                "Only the contract client can review submissions"
            )

        if contract.status != "active":
            raise ValueError(
                "Only submissions belonging to active contracts can be reviewed"
            )

        if submission.status != "submitted":
            raise ValueError(
                "This submission has already been reviewed"
            )

        if milestone.status != "submitted":
            raise ValueError(
                "This milestone is not awaiting review"
            )

        # Update submission and milestone statuses.
        submission.status = submission_status
        submission.reviewed_at = datetime.now(timezone.utc)
        milestone.status = milestone_status

        db.session.commit()

        return {
            "submission_id": str(submission.submission_id),
            "milestone_id": str(submission.milestone_id),
            "status": submission.status,
            "reviewed_at": (
                submission.reviewed_at.isoformat()
                if submission.reviewed_at else None
            ),
            "milestone_status": milestone.status
        }

    except (LookupError, PermissionError, ValueError):
        db.session.rollback()
        raise

    except Exception:
        db.session.rollback()
        raise
