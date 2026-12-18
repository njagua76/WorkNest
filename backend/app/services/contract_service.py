from app.extensions import db
from app.models.contract import Contract


def get_user_contracts(user_id):
    """
    Retrieve all contracts belonging to a client or freelancer.

    A user can see a contract only if they are either
    the client or the freelancer involved.
    """

    contracts = (
        Contract.query
        .filter(
            db.or_(
                Contract.client_user_id == user_id,
                Contract.freelancer_user_id == user_id
            )
        )
        .order_by(Contract.created_at.desc())
        .all()
    )

    return [
        {
            "contract_id": str(contract.contract_id),
            "proposal_id": str(contract.proposal_id),
            "job_id": str(contract.job_id),
            "client_user_id": str(contract.client_user_id),
            "freelancer_user_id": str(contract.freelancer_user_id),
            "agreed_amount": str(contract.agreed_amount),
            "status": contract.status,
            "start_date": (
                contract.start_date.isoformat()
                if contract.start_date else None
            ),
            "end_date": (
                contract.end_date.isoformat()
                if contract.end_date else None
            ),
            "created_at": (
                contract.created_at.isoformat()
                if contract.created_at else None
            )
        }
        for contract in contracts
    ]

def get_contract_details(user_id, contract_id):
    """
    Retrieve one contract if the requesting user
    is either the client or freelancer.
    """

    contract = Contract.query.filter_by(
        contract_id=contract_id
    ).first()

    if not contract:
        raise LookupError("Contract not found")

    if (
        str(contract.client_user_id) != str(user_id)
        and str(contract.freelancer_user_id) != str(user_id)
    ):
        raise PermissionError(
            "You are not authorized to view this contract"
        )

    return {
        "contract_id": str(contract.contract_id),
        "proposal_id": str(contract.proposal_id),
        "job_id": str(contract.job_id),
        "client_user_id": str(contract.client_user_id),
        "freelancer_user_id": str(contract.freelancer_user_id),
        "agreed_amount": str(contract.agreed_amount),
        "status": contract.status,
        "start_date": (
            contract.start_date.isoformat()
            if contract.start_date else None
        ),
        "end_date": (
            contract.end_date.isoformat()
            if contract.end_date else None
        ),
        "created_at": (
            contract.created_at.isoformat()
            if contract.created_at else None
        )
    }
