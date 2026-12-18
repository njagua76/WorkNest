
from flask import Flask

from app.config import Config
from app.extensions import db, migrate, jwt, cors

from app.models.user import User

from app.routes.auth import auth_bp
from app.routes.category import category_bp
from app.routes.job import job_bp
from app.routes.proposal import proposal_bp
from app.routes.contract import contract_bp
from app.routes.milestone import milestone_bp
from app.routes.submission import submission_bp


def create_app():
    # Create the Flask application
    app = Flask(__name__)

    # Load our configuration
    app.config.from_object(Config)

    # Initialize our extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)

    # Register authentication routes
    app.register_blueprint(auth_bp)

    # Register category routes
    app.register_blueprint(category_bp)

    # Register job routes
    app.register_blueprint(job_bp)

    # Register proposal routes
    app.register_blueprint(proposal_bp)

    # Register contract routes
    app.register_blueprint(contract_bp)

    # Register milestone routes
    app.register_blueprint(milestone_bp)

    # Register submission routes
    app.register_blueprint(submission_bp)

    # Health-check endpoint
    @app.route("/api/health", methods=["GET"])
    def home():
        try:
            db.session.execute(db.text("SELECT 1"))

            return {
                "message": "WorkNest API is running!",
                "database": "Connected successfully"
            }, 200

        except Exception:
            db.session.rollback()

            return {
                "message": "Database connection failed."
            }, 500

    return app
