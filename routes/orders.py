from decimal import Decimal

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from flask_login import current_user
from sqlalchemy import select

from app import db
from models import Order, OrderItem, Product

orders_bp = Blueprint("orders", __name__)


@orders_bp.route("/checkout", methods=["GET", "POST"])
def checkout():
    cart = session.get("cart", {})
    if not cart:
        flash("سلتك فارغة، أضيفي بعض المنتجات أولاً.", "info")
        return redirect(url_for("products.catalog"))

    try:
        ids = [int(product_id) for product_id in cart]
        quantities = {int(product_id): int(quantity) for product_id, quantity in cart.items()}
    except (TypeError, ValueError):
        session["cart"] = {}
        flash("تعذر قراءة السلة. يرجى إضافة المنتجات مجدداً.", "error")
        return redirect(url_for("cart.view_cart"))
    products = Product.query.filter(Product.id.in_(ids)).all()
    by_id = {product.id: product for product in products}
    rows = [
        {"product": by_id[product_id], "quantity": quantities[product_id],
         "subtotal": by_id[product_id].price * quantities[product_id]}
        for product_id in ids if product_id in by_id and quantities[product_id] > 0
    ]
    total = sum((row["subtotal"] for row in rows), start=Decimal("0"))
    if len(rows) != len(ids):
        flash("بعض المنتجات لم تعد متاحة. راجعي سلتك قبل إتمام الطلب.", "error")
        return redirect(url_for("cart.view_cart"))

    if request.method == "POST":
        name = request.form.get("customer_name", "").strip()
        phone = request.form.get("phone", "").strip()
        city = request.form.get("city", "").strip()
        address = request.form.get("address", "").strip()
        notes = request.form.get("notes", "").strip()
        if (not name or len(name) > 120 or not phone or len(phone) > 30
                or not city or len(city) > 100 or not address or len(address) > 255
                or len(notes) > 2000):
            flash("يرجى تعبئة الاسم والهاتف والمدينة والعنوان بشكل صحيح.", "error")
        else:
            try:
                locked = db.session.execute(
                    select(Product).where(Product.id.in_(ids)).with_for_update()
                ).scalars().all()
                locked_by_id = {product.id: product for product in locked}
                if any(pid not in locked_by_id or locked_by_id[pid].stock < quantities[pid]
                       for pid in ids):
                    db.session.rollback()
                    flash("تغير المخزون أثناء إتمام الطلب. راجعي الكميات وحاولي مجدداً.", "error")
                    return redirect(url_for("cart.view_cart"))
                order = Order(
                    user_id=current_user.id if current_user.is_authenticated else None,
                    customer_name=name,
                    phone=phone,
                    city=city,
                    address=address,
                    notes=notes or None,
                    total_amount=Decimal("0"),
                    status="Pending",
                )
                db.session.add(order)
                order_total = Decimal("0")
                for product_id in ids:
                    product = locked_by_id[product_id]
                    quantity = quantities[product_id]
                    price = product.price
                    order.items.append(OrderItem(
                        product_id=product.id, quantity=quantity, unit_price=price
                    ))
                    order_total += price * quantity
                    product.stock -= quantity
                order.total_amount = order_total
                db.session.commit()
            except Exception:
                db.session.rollback()
                raise
            session["cart"] = {}
            return redirect(url_for("orders.confirmation", order_id=order.id))
    else:
        name = current_user.full_name if current_user.is_authenticated else ""
        phone = current_user.phone or "" if current_user.is_authenticated else ""
    return render_template(
        "checkout.html", rows=rows, total=total, name=name, phone=phone
    )


@orders_bp.get("/confirmation/<int:order_id>")
def confirmation(order_id):
    order = db.get_or_404(Order, order_id)
    if order.user_id and (not current_user.is_authenticated or order.user_id != current_user.id):
        return redirect(url_for("auth.login"))
    return render_template("order_confirmation.html", order=order)
