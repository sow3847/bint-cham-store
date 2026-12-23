from flask import Blueprint, abort, redirect, render_template, request, session, url_for

from models import Category, Product

main_bp = Blueprint("main", __name__)
SUPPORTED_LANGUAGES = {"ar", "en", "fr"}


@main_bp.post("/language")
def set_language():
    language = request.form.get("language", "")
    if language not in SUPPORTED_LANGUAGES:
        abort(400)
    session["language"] = language

    next_url = request.form.get("next", "")
    if (not next_url.startswith("/") or next_url.startswith("//")
            or "\\" in next_url):
        next_url = url_for("main.home")
    return redirect(next_url)


@main_bp.get("/")
def home():
    categories = Category.query.order_by(Category.name.asc()).all()
    featured = Product.query.filter(Product.stock > 0).order_by(
        Product.created_at.desc()
    ).limit(8).all()
    newest = Product.query.order_by(Product.created_at.desc()).limit(4).all()
    return render_template(
        "index.html", categories=categories, featured=featured, newest=newest
    )


@main_bp.get("/contact")
def contact():
    return render_template("contact.html")
