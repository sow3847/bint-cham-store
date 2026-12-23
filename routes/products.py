from decimal import Decimal, InvalidOperation

from flask import Blueprint, abort, render_template, request
from sqlalchemy import or_

from app import db
from models import Category, Product

products_bp = Blueprint("products", __name__)


@products_bp.get("/")
def catalog():
    query = Product.query
    search = request.args.get("q", "").strip()[:100]
    category_id = request.args.get("category", type=int)
    sort = request.args.get("sort", "newest")
    minimum = request.args.get("min_price", "").strip()
    maximum = request.args.get("max_price", "").strip()
    if search:
        query = query.filter(
            or_(Product.name.ilike("%{}%".format(search)),
                Product.description.ilike("%{}%".format(search)))
        )
    if category_id:
        query = query.filter(Product.category_id == category_id)
    try:
        if minimum:
            query = query.filter(Product.price >= Decimal(minimum))
        if maximum:
            query = query.filter(Product.price <= Decimal(maximum))
    except InvalidOperation:
        minimum, maximum = "", ""
    sort_options = {
        "newest": Product.created_at.desc(),
        "price_asc": Product.price.asc(),
        "price_desc": Product.price.desc(),
        "name": Product.name.asc(),
    }
    query = query.order_by(sort_options.get(sort, sort_options["newest"]))
    pagination = query.paginate(
        page=request.args.get("page", 1, type=int), per_page=12, error_out=False
    )
    return render_template(
        "products.html",
        pagination=pagination,
        categories=Category.query.order_by(Category.name.asc()).all(),
        search=search,
        selected_category=category_id,
        selected_sort=sort,
        min_price=minimum,
        max_price=maximum,
    )


@products_bp.get("/<int:product_id>")
def detail(product_id):
    product = db.get_or_404(Product, product_id)
    related = Product.query.filter(
        Product.id != product.id, Product.category_id == product.category_id
    ).order_by(Product.created_at.desc()).limit(4).all()
    return render_template("product_details.html", product=product, related=related)
