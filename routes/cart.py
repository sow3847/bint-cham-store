from flask import Blueprint, flash, redirect, render_template, request, session, url_for

from models import Product

cart_bp = Blueprint("cart", __name__)


def cart_contents():
    cart = session.get("cart", {})
    products = Product.query.filter(Product.id.in_([int(pid) for pid in cart])).all() if cart else []
    rows = []
    for product in products:
        quantity = int(cart.get(str(product.id), 0))
        if quantity > 0:
            rows.append({"product": product, "quantity": quantity,
                         "subtotal": product.price * quantity})
    return rows


@cart_bp.get("/")
def view_cart():
    rows = cart_contents()
    total = sum((row["subtotal"] for row in rows), start=0)
    return render_template("cart.html", rows=rows, total=total)


@cart_bp.post("/add/<int:product_id>")
def add(product_id):
    product = Product.query.get_or_404(product_id)
    quantity = request.form.get("quantity", default="1")
    try:
        quantity = int(quantity)
    except (TypeError, ValueError):
        quantity = 0
    cart = session.get("cart", {})
    current_quantity = int(cart.get(str(product_id), 0))
    if quantity < 1:
        flash("الكمية غير صحيحة.", "error")
    elif product.stock < current_quantity + quantity:
        flash("الكمية المطلوبة غير متوفرة حالياً.", "error")
    else:
        cart[str(product_id)] = current_quantity + quantity
        session["cart"] = cart
        flash("أضيف المنتج إلى سلتك.", "success")
    return redirect(url_for("products.detail", product_id=product.id))


@cart_bp.post("/update/<int:product_id>")
def update(product_id):
    product = Product.query.get_or_404(product_id)
    try:
        quantity = int(request.form.get("quantity", "0"))
    except ValueError:
        quantity = 0
    cart = session.get("cart", {})
    if quantity <= 0:
        cart.pop(str(product_id), None)
    elif quantity <= product.stock:
        cart[str(product_id)] = quantity
    else:
        flash("الكمية تتجاوز المخزون المتاح.", "error")
    session["cart"] = cart
    return redirect(url_for("cart.view_cart"))


@cart_bp.post("/remove/<int:product_id>")
def remove(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart
    flash("تم حذف المنتج من السلة.", "success")
    return redirect(url_for("cart.view_cart"))
