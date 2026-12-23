import click
from datetime import datetime
from pathlib import Path
from flask import Flask, flash, redirect, render_template, url_for
from flask_login import LoginManager
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect
from translations import translate

db = SQLAlchemy()
migrate = Migrate()
csrf = CSRFProtect()
login_manager = LoginManager()
login_manager.login_view = "auth.login"
login_manager.login_message = "يرجى تسجيل الدخول للمتابعة."
login_manager.login_message_category = "info"


def create_app(config_object="config.Config"):
    app = Flask(__name__)
    app.config.from_object(config_object)
    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("Set SECRET_KEY in your environment before starting the app.")
    Path(app.instance_path).mkdir(parents=True, exist_ok=True)
    app.config["UPLOAD_FOLDER"].mkdir(parents=True, exist_ok=True)

    db.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)
    login_manager.init_app(app)

    from models import User

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    from routes.admin import admin_bp
    from routes.auth import auth_bp
    from routes.cart import cart_bp
    from routes.main import main_bp
    from routes.orders import orders_bp
    from routes.products import products_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(products_bp, url_prefix="/products")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(cart_bp, url_prefix="/cart")
    app.register_blueprint(orders_bp, url_prefix="/orders")
    app.register_blueprint(admin_bp, url_prefix="/admin")

    @app.context_processor
    def shared_template_values():
        from flask import session

        cart = session.get("cart", {})
        language = session.get("language", "ar")
        if language not in {"ar", "en", "fr"}:
            language = "ar"
        return {
            "cart_count": sum(int(qty) for qty in cart.values()),
            "current_language": language,
            "text_direction": "rtl" if language == "ar" else "ltr",
            "t": lambda message: translate(message, language),
            "whatsapp_number": app.config["STORE_WHATSAPP"],
            "store_address": app.config["STORE_ADDRESS"],
            "store_maps_url": app.config["STORE_MAPS_URL"],
            "store_map_embed_url": app.config["STORE_MAP_EMBED_URL"],
            "store_map_rating": app.config["STORE_MAP_RATING"],
            "store_map_review_count": app.config["STORE_MAP_REVIEW_COUNT"],
            "now": datetime.utcnow,
        }

    @app.cli.command("create-admin")
    @click.option("--email", prompt=True)
    @click.option("--name", prompt="Administrator name")
    @click.password_option()
    def create_admin(email, name, password):
        """Create an administrator account without storing a plaintext password."""
        from models import User

        normalized_email = email.strip().lower()
        if User.query.filter_by(email=normalized_email).first():
            raise click.ClickException("An account with that email already exists.")
        if len(password) < 10:
            raise click.ClickException("Password must contain at least 10 characters.")
        user = User(full_name=name.strip(), email=normalized_email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo("Administrator account created.")

    @app.errorhandler(404)
    def not_found(_error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(413)
    def upload_too_large(_error):
        flash("حجم الملف أكبر من الحد المسموح (5 ميغابايت).", "error")
        return redirect(url_for("admin.products"))

    return app


app = create_app()
