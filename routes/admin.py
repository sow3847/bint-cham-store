import os
from functools import wraps
from decimal import Decimal, InvalidOperation
from uuid import uuid4

from flask import Blueprint, current_app, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user
from PIL import Image, UnidentifiedImageError
from sqlalchemy.exc import IntegrityError
from werkzeug.utils import secure_filename

from app import db
from models import Category, Order, OrderItem, Product, ProductImage, User

admin_bp = Blueprint("admin", __name__)
ALLOWED_EXTENSIONS = {"jpg", "jpeg", "png", "webp", "gif"}


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash("هذه الصفحة مخصصة لإدارة المتجر.", "error")
            return redirect(url_for("admin.login"))
        return view(*args, **kwargs)
    return wrapped


def save_image(file_storage):
    if not file_storage or not file_storage.filename:
        return None
    filename = secure_filename(file_storage.filename)
    extension = filename.rsplit(".", 1)[-1].lower() if "." in filename else ""
    if extension not in ALLOWED_EXTENSIONS or not (file_storage.mimetype or "").startswith("image/"):
        raise ValueError("يرجى اختيار صورة بصيغة JPG أو PNG أو WEBP أو GIF.")
    stored_name = "{}.{}".format(uuid4().hex, extension)
    destination = current_app.config["UPLOAD_FOLDER"] / stored_name
    try:
        image = Image.open(file_storage.stream)
        if image.format not in {"JPEG", "PNG", "WEBP", "GIF"} or image.width * image.height > 25000000:
            raise ValueError("الصورة كبيرة جداً أو بصيغتها غير مدعومة.")
        image.verify()
        file_storage.stream.seek(0)
        image = Image.open(file_storage.stream)
        image.load()
        if extension in {"jpg", "jpeg"}:
            image = image.convert("RGB")
            image.save(destination, format="JPEG", optimize=True)
        else:
            image.save(destination, format={"png": "PNG", "webp": "WEBP", "gif": "GIF"}[extension])
    except ValueError:
        raise
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise ValueError("تعذر قراءة الصورة. اختاري ملف صورة صالحاً.") from error
    return "uploads/" + stored_name


def ensure_default_admin():
    admin = User.query.filter_by(role="admin").first()
    if not admin:
        initial_password = os.getenv("ADMIN_INITIAL_PASSWORD", "ppoollkk")
        admin = User(
            full_name="Administrator",
            email="admin@bintcham.local",
            role="admin",
        )
        admin.set_password(initial_password)
        db.session.add(admin)
        db.session.commit()
    return admin


@admin_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated and current_user.is_admin:
        return redirect(url_for("admin.dashboard"))
    ensure_default_admin()
    if request.method == "POST":
        password = request.form.get("password", "")
        admins = User.query.filter_by(role="admin").all()
        matched_admin = next(
            (admin for admin in admins if admin.check_password(password)), None
        )
        if matched_admin:
            login_user(matched_admin)
            return redirect(url_for("admin.dashboard"))
        flash("كلمة المرور غير صحيحة.", "error")
    return render_template("admin/login.html")


@admin_bp.route("/password", methods=["GET", "POST"])
@admin_required
def change_password():
    if request.method == "POST":
        current_password = request.form.get("current_password", "")
        new_password = request.form.get("new_password", "")
        confirm_password = request.form.get("confirm_password", "")
        if not current_user.check_password(current_password):
            flash("كلمة المرور الحالية غير صحيحة.", "error")
        elif len(new_password) < 6:
            flash("يجب أن تتكون كلمة المرور الجديدة من 6 أحرف على الأقل.", "error")
        elif new_password != confirm_password:
            flash("كلمتا المرور غير متطابقتين.", "error")
        else:
            current_user.set_password(new_password)
            db.session.commit()
            flash("تم تحديث كلمة مرور الإدارة بنجاح.", "success")
            return redirect(url_for("admin.change_password"))
    return render_template("admin/change_password.html")


@admin_bp.post("/logout")
@admin_required
def logout():
    logout_user()
    flash("تم تسجيل الخروج من لوحة الإدارة.", "success")
    return redirect(url_for("admin.login"))


@admin_bp.get("/dashboard")
@admin_required
def dashboard():
    return render_template(
        "admin/dashboard.html",
        product_count=Product.query.count(),
        order_count=Order.query.count(),
        customer_count=User.query.filter_by(role="customer").count(),
        recent_orders=Order.query.order_by(Order.created_at.desc()).limit(8).all(),
    )


@admin_bp.get("/products")
@admin_required
def products():
    return render_template(
        "admin/products.html",
        products=Product.query.order_by(Product.created_at.desc()).all(),
    )


def product_form_data(product=None):
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    price = request.form.get("price", "").strip()
    stock = request.form.get("stock", "").strip()
    category_value = request.form.get("category_id", "").strip()
    try:
        price_value = Decimal(price)
        stock_value = int(stock)
        category_id = int(category_value) if category_value else None
        if (not price_value.is_finite() or price_value <= 0
                or price_value.as_tuple().exponent < -2 or stock_value < 0):
            raise ValueError
        if category_id and not db.session.get(Category, category_id):
            raise ValueError
    except (ValueError, TypeError, InvalidOperation):
        raise ValueError("تحققي من السعر والمخزون والقسم.")
    if not name or len(name) > 180 or not description:
        raise ValueError("الاسم والوصف مطلوبان.")
    extras = [extra for extra in request.files.getlist("gallery") if extra and extra.filename]
    if len(extras) > 2:
        raise ValueError("يسمح بثلاث صور للمنتج: صورة رئيسية وصورتان إضافيتان كحد أقصى.")
    image = save_image(request.files.get("image"))
    if product:
        product.name = name
        product.description = description
        product.price = price_value
        product.stock = stock_value
        product.category_id = category_id
        if image:
            product.image = image
    else:
        if not image:
            raise ValueError("أضيفي صورة رئيسية للمنتج.")
        product = Product(
            name=name, description=description, price=price_value,
            stock=stock_value, category_id=category_id, image=image,
        )
        db.session.add(product)
    if extras and product.images:
        product.images.clear()
    for extra in extras:
        image_path = save_image(extra)
        if image_path:
            product.images.append(ProductImage(image_path=image_path))
    return product


@admin_bp.route("/products/add", methods=["GET", "POST"])
@admin_required
def add_product():
    categories = Category.query.order_by(Category.name.asc()).all()
    if request.method == "POST":
        try:
            product = product_form_data()
            db.session.commit()
            flash("تمت إضافة المنتج.", "success")
            return redirect(url_for("admin.products"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
        except Exception:
            db.session.rollback()
            raise
    return render_template("admin/product_form.html", product=None, categories=categories)


@admin_bp.route("/products/<int:product_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_product(product_id):
    product = db.get_or_404(Product, product_id)
    categories = Category.query.order_by(Category.name.asc()).all()
    if request.method == "POST":
        try:
            product_form_data(product)
            db.session.commit()
            flash("تم تحديث المنتج.", "success")
            return redirect(url_for("admin.products"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
        except Exception:
            db.session.rollback()
            raise
    return render_template("admin/product_form.html", product=product, categories=categories)


@admin_bp.post("/products/<int:product_id>/delete")
@admin_required
def delete_product(product_id):
    product = db.get_or_404(Product, product_id)
    if OrderItem.query.filter_by(product_id=product.id).first():
        flash("لا يمكن حذف منتج مرتبط بطلبات سابقة؛ يمكنك تعديل مخزونه إلى صفر.", "error")
    else:
        db.session.delete(product)
        db.session.commit()
        flash("تم حذف المنتج.", "success")
    return redirect(url_for("admin.products"))


@admin_bp.route("/categories", methods=["GET", "POST"])
@admin_required
def categories():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        try:
            if not name or len(name) > 100:
                raise ValueError("اسم القسم مطلوب.")
            image = save_image(request.files.get("image"))
            category = Category(name=name, description=description or None, image=image)
            db.session.add(category)
            db.session.commit()
            flash("تمت إضافة القسم.", "success")
            return redirect(url_for("admin.categories"))
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
        except IntegrityError:
            db.session.rollback()
            flash("يوجد قسم بهذا الاسم بالفعل.", "error")
    return render_template(
        "admin/categories.html", categories=Category.query.order_by(Category.name.asc()).all()
    )


@admin_bp.route("/categories/<int:category_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_category(category_id):
    category = db.get_or_404(Category, category_id)
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        description = request.form.get("description", "").strip()
        if not name or len(name) > 100:
            flash("اسم القسم مطلوب.", "error")
        else:
            category.name = name
            category.description = description or None
            try:
                image = save_image(request.files.get("image"))
                if image:
                    category.image = image
                db.session.commit()
                flash("تم تحديث القسم.", "success")
                return redirect(url_for("admin.categories"))
            except ValueError as error:
                db.session.rollback()
                flash(str(error), "error")
            except IntegrityError:
                db.session.rollback()
                flash("يوجد قسم بهذا الاسم بالفعل.", "error")
    return render_template("admin/category_form.html", category=category)


@admin_bp.post("/categories/<int:category_id>/delete")
@admin_required
def delete_category(category_id):
    category = db.get_or_404(Category, category_id)
    for product in category.products:
        product.category_id = None
    db.session.delete(category)
    db.session.commit()
    flash("حُذف القسم، وبقيت منتجاته دون قسم.", "success")
    return redirect(url_for("admin.categories"))


@admin_bp.get("/orders")
@admin_required
def orders():
    return render_template(
        "admin/orders.html",
        orders=Order.query.order_by(Order.created_at.desc()).all(),
        statuses=Order.STATUSES,
    )


@admin_bp.post("/orders/<int:order_id>/status")
@admin_required
def update_order_status(order_id):
    order = db.get_or_404(Order, order_id)
    status = request.form.get("status", "")
    if status not in Order.STATUSES:
        flash("حالة الطلب غير صالحة.", "error")
    elif status != order.status:
        try:
            if order.status == "Delivered":
                raise ValueError("لا يمكن تغيير حالة طلب تم تسليمه.")
            if status == "Cancelled" and order.status != "Cancelled":
                for item in order.items:
                    item.product.stock += item.quantity
            elif order.status == "Cancelled" and status != "Cancelled":
                if any(item.product.stock < item.quantity for item in order.items):
                    raise ValueError("المخزون الحالي لا يكفي لإعادة تفعيل هذا الطلب.")
                for item in order.items:
                    item.product.stock -= item.quantity
            order.status = status
            db.session.commit()
            flash("تم تحديث حالة الطلب.", "success")
        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")
    return redirect(url_for("admin.orders"))


@admin_bp.get("/customers")
@admin_required
def customers():
    return render_template(
        "admin/customers.html",
        customers=User.query.filter_by(role="customer").order_by(User.created_at.desc()).all(),
    )


@admin_bp.get("/customers/<int:customer_id>")
@admin_required
def customer_detail(customer_id):
    customer = db.get_or_404(User, customer_id)
    if customer.role != "customer":
        return redirect(url_for("admin.customers"))
    return render_template(
        "admin/customer_detail.html",
        customer=customer,
        orders=customer.orders.order_by(Order.created_at.desc()).all(),
    )
