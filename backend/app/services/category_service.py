
from app.models.category import Category


def get_all_categories():
    """
    Retrieve all available job categories.
    """
    categories = (
        Category.query
        .order_by(Category.category_name.asc())
        .all()
    )

    return categories
