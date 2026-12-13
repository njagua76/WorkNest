
from flask import Blueprint, jsonify

from app.services.category_service import get_all_categories


category_bp = Blueprint(
    "categories",
    __name__,
    url_prefix="/api/categories"
)


@category_bp.route("/", methods=["GET"])
def get_categories():

    categories = get_all_categories()

    return jsonify({
        "message": "Categories retrieved successfully",
        "categories": [
            {
                "category_id": str(category.category_id),
                "category_name": category.category_name,
                "description": category.description
            }
            for category in categories
        ]
    }), 200
