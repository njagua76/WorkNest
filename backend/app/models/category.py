
from app.extensions import db
from sqlalchemy.dialects.postgresql import UUID


class Category(db.Model):
    __tablename__ = "categories"

    category_id = db.Column(
        UUID(as_uuid=True),
        primary_key=True,
        server_default=db.text("gen_random_uuid()")
    )

    category_name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    description = db.Column(db.Text)

    created_at = db.Column(
        db.DateTime(timezone=True),
        server_default=db.func.now()
    )

    def __repr__(self):
        return f"<Category {self.category_name}>"
