
from datetime import date
from decimal import Decimal, InvalidOperation
from uuid import UUID as UUIDValue

from app.extensions import db
from app.models.category import Category
from app.models.job import Job


ALLOWED_JOB_TYPES = {"fixed", "hourly"}

ALLOWED_EXPERIENCE_LEVELS = {
    "beginner",
    "intermediate",
    "expert"
}


def validate_job_data(data):

    # Ensure the request contains a valid JSON object
    if not isinstance(data, dict):
        raise ValueError("Request body must contain valid JSON")

    title = data.get("title")
    description = data.get("description")
    category_id = data.get("category_id")
    budget = data.get("budget")
    job_type = data.get("job_type")
    experience_level = data.get("experience_level")
    deadline = data.get("deadline")

    # Validate required text fields
    if not isinstance(title, str) or not title.strip():
        raise ValueError("Job title is required")

    if not isinstance(description, str) or not description.strip():
        raise ValueError("Job description is required")

    # Validate category ID
    if not category_id:
        raise ValueError("Category is required")

    try:
        category_uuid = UUIDValue(str(category_id))
    except (ValueError, TypeError, AttributeError):
        raise ValueError("Invalid category ID")

    category = Category.query.filter_by(
        category_id=category_uuid
    ).first()

    if not category:
        raise ValueError("Selected category does not exist")

    # Validate budget
    try:
        if isinstance(budget, bool) or budget is None:
            raise InvalidOperation

        budget = Decimal(str(budget))

    except (InvalidOperation, TypeError, ValueError):
        raise ValueError("Enter a valid positive budget")

    if not budget.is_finite() or budget <= 0:
        raise ValueError("Budget must be greater than zero")

    # Validate job type
    if not isinstance(job_type, str):
        raise ValueError("Job type must be fixed or hourly")

    job_type = job_type.strip().lower()

    if job_type not in ALLOWED_JOB_TYPES:
        raise ValueError("Job type must be fixed or hourly")

    # Validate experience level if provided
    if experience_level is not None:
        if not isinstance(experience_level, str):
            raise ValueError("Invalid experience level")

        experience_level = experience_level.strip().lower()

        if experience_level not in ALLOWED_EXPERIENCE_LEVELS:
            raise ValueError(
                "Experience level must be beginner, intermediate or expert"
            )

    # Validate deadline if provided
    if deadline is not None:
        if not isinstance(deadline, str):
            raise ValueError("Deadline must be a date in YYYY-MM-DD format")

        try:
            deadline = date.fromisoformat(deadline)
        except ValueError:
            raise ValueError("Deadline must use YYYY-MM-DD format")

        if deadline < date.today():
            raise ValueError("Deadline cannot be in the past")

    # Return the cleaned and validated information
    return {
        "title": title.strip(),
        "description": description.strip(),
        "category_id": category.category_id,
        "budget": budget,
        "job_type": job_type,
        "experience_level": experience_level,
        "deadline": deadline
    }


def create_job(client_user_id, data):

    # Validate all submitted job information
    validated_data = validate_job_data(data)

    # Create a new Job object
    new_job = Job(
        client_user_id=client_user_id,
        category_id=validated_data["category_id"],
        title=validated_data["title"],
        description=validated_data["description"],
        budget=validated_data["budget"],
        job_type=validated_data["job_type"],
        experience_level=validated_data["experience_level"],
        deadline=validated_data["deadline"]
    )

    try:
        db.session.add(new_job)
        db.session.commit()

        return new_job

    except Exception:
        db.session.rollback()
        raise


def get_open_jobs():
    jobs = (
        db.session.query(Job, Category.category_name)
        .join(Category, Job.category_id == Category.category_id)
        .filter(Job.status == "open")
        .order_by(Job.created_at.desc())
        .all()
    )

    return jobs
