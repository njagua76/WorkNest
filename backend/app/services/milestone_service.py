
from datetime import date
from decimal import Decimal, InvalidOperation

from app.extensions import db
from app.models.contract import Contract
from app.models.milestone import Milestone


def validate_milestone_data(data):
    """
    Validate milestone details before creating a milestone.
    """

    if not isinstance(data, dict):
        raise ValueError("Request body must be a JSON object")

    title = data.get("title")

    if not isinstance(title, str) or not title.strip():
        raise ValueError("Milestone title is required")

    title = title.strip()

    if len(title) > 200:
        raise ValueError("Milestone title cannot exceed 200 characters")

    description = data.get("description")

    if description is not None and not isinstance(description, str):
        raise ValueError("Description must be text")

    amount = data.get("amount")

    if amount is None or isinstance(amount, bool):
        raise ValueError("Milestone amount is required")

    try:
        amount = Decimal(str(amount))
    except (InvalidOperation, ValueError):
        raise ValueError("Milestone amount must be a valid number")

    if not amount.is_finite() or amount <= 0:
        raise ValueError("Milestone amount must be greater than zero")

    due_date = data.get("due_date")

    if due_date is not None:
        if not isinstance(due_date, str):
            raise ValueError("Due date must use YYYY-MM-DD format")

        try:
            due_date = date.fromisoformat(due_date)
        except ValueError:
            raise ValueError("Invalid due date. Use YYYY-MM-DD format")

        if due_date < date.today():
            raise ValueError("Due date cannot be in the past")

    return {
        "title": title,
        "description": description.strip() if description else None,
        "amount": amount,
        "due_date": due_date
    }


def create_milestone(client_user_id, contract_id, data):
    """
    Create a milestone for a contract.

    Only the contract's client can create milestones.
    Combined milestone amounts cannot exceed the contract value.
    """

    cleaned_data = validate_milestone_data(data)

    try:
        # Lock the contract while checking its milestone budget.
        contract = (
            Contract.query
            .filter_by(contract_id=contract_id)
            .with_for_update()
            .first()
        )

        if not contract:
            raise LookupError("Contract not found")

        if str(contract.client_user_id) != str(client_user_id):
            raise PermissionError(
                "Only the contract client can create milestones"
            )

        if contract.status != "active":
            raise ValueError(
                "Milestones can only be added to active contracts"
            )

        # Calculate the amount already allocated to milestones.
        existing_total = db.session.query(
            db.func.coalesce(db.func.sum(Milestone.amount), 0)
        ).filter(
            Milestone.contract_id == contract.contract_id
        ).scalar()

        new_total = Decimal(str(existing_total)) + cleaned_data["amount"]

        if new_total > contract.agreed_amount:
            raise ValueError(
                "Total milestone amounts cannot exceed the contract amount"
            )

        milestone = Milestone(
            contract_id=contract.contract_id,
            title=cleaned_data["title"],
            description=cleaned_data["description"],
            amount=cleaned_data["amount"],
            due_date=cleaned_data["due_date"]
        )

        db.session.add(milestone)
        db.session.commit()

        return {
            "milestone_id": str(milestone.milestone_id),
            "contract_id": str(milestone.contract_id),
            "title": milestone.title,
            "description": milestone.description,
            "amount": str(milestone.amount),
            "due_date": (
                milestone.due_date.isoformat()
                if milestone.due_date else None
            ),
            "status": milestone.status,
            "created_at": (
                milestone.created_at.isoformat()
                if milestone.created_at else None
            )
        }

    except (LookupError, PermissionError, ValueError):
        db.session.rollback()
        raise

    except Exception:
        db.session.rollback()
        raise


def get_contract_milestones(user_id, contract_id):
    """
    Retrieve all milestones belonging to a contract.

    Only the contract's client and freelancer can view them.
    """

    contract = Contract.query.filter_by(
        contract_id=contract_id
    ).first()

    if not contract:
        raise LookupError("Contract not found")

    # Check whether the requesting user belongs to this contract.
    if (
        str(contract.client_user_id) != str(user_id)
        and str(contract.freelancer_user_id) != str(user_id)
    ):
        raise PermissionError(
            "You are not authorized to view these milestones"
        )

    milestones = (
        Milestone.query
        .filter_by(contract_id=contract.contract_id)
        .order_by(Milestone.created_at.asc())
        .all()
    )

    return [
        {
            "milestone_id": str(milestone.milestone_id),
            "contract_id": str(milestone.contract_id),
            "title": milestone.title,
            "description": milestone.description,
            "amount": str(milestone.amount),
            "due_date": (
                milestone.due_date.isoformat()
                if milestone.due_date else None
            ),
            "status": milestone.status,
            "created_at": (
                milestone.created_at.isoformat()
                if milestone.created_at else None
            )
        }
        for milestone in milestones
    ]
