from urllib.parse import urljoin, urlsplit

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from email_validator import EmailNotValidError, validate_email

from app import db
from models import Order, User

auth_bp = Blueprint("auth", __name__)


def normalized_email(value):
    try:
        return validate_email(value, check_deliverability=False).normalized
    except EmailNotValidError:
        return None


def safe_redirect_target(target):
    if not target:
        return None
    ref = urlsplit(request.host_url)
    test = urlsplit(urljoin(request.host_url, target))
    if test.scheme in ("http", "https") and ref.netloc == test.netloc:
        return target
    return None


@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = normalized_email(request.form.get("email", "").strip())
        phone = request.form.get("phone", "").strip()
        password = request.form.get("password", "")
        confirm = request.form.get("confirm_password", "")
        if not name or len(name) > 120 or not email or len(email) > 255:
            flash("يرجى إدخال الاسم والبريد الإلكتروني بشكل صحيح.", "error")
        elif len(password) < 8:
            flash("يجب أن تتكون كلمة المرور من 8 أحرف على الأقل.", "error")
        elif password != confirm:
            flash("كلمتا المرور غير متطابقتين.", "error")
        elif User.query.filter_by(email=email).first():
            flash("هذا البريد الإلكتروني مسجل مسبقاً.", "error")
        else:
            user = User(full_name=name, email=email, phone=phone or None)
            user.set_password(password)
            db.session.add(user)
            db.session.commit()
            login_user(user)
            flash("مرحباً بك في بنت شام!", "success")
            return redirect(url_for("main.home"))
    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.home"))
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password) and not user.is_admin:
            login_user(user, remember=bool(request.form.get("remember")))
            flash("تم تسجيل الدخول بنجاح.", "success")
            return redirect(safe_redirect_target(request.args.get("next")) or url_for("main.home"))
        flash("البريد الإلكتروني أو كلمة المرور غير صحيحة.", "error")
    return render_template("login.html")


@auth_bp.route("/logout", methods=["POST"])
@login_required
def logout():
    logout_user()
    flash("تم تسجيل الخروج.", "success")
    return redirect(url_for("main.home"))


@auth_bp.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        name = request.form.get("full_name", "").strip()
        email = normalized_email(request.form.get("email", "").strip())
        phone = request.form.get("phone", "").strip()
        duplicate = User.query.filter(
            User.email == email, User.id != current_user.id
        ).first()
        if not name or len(name) > 120 or not email or duplicate:
            flash("يرجى التحقق من الاسم والبريد الإلكتروني.", "error")
        else:
            current_user.full_name = name
            current_user.email = email
            current_user.phone = phone or None
            db.session.commit()
            flash("تم تحديث بياناتك.", "success")
            return redirect(url_for("auth.profile"))
    return render_template(
        "profile.html",
        orders=current_user.orders.order_by(Order.created_at.desc()).all(),
    )
