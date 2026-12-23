import os

from app import app, db
from models import User


def bootstrap_admin():
    keys = (
        "INITIAL_ADMIN_EMAIL",
        "INITIAL_ADMIN_NAME",
        "INITIAL_ADMIN_PASSWORD",
    )
    values = {key: os.getenv(key) for key in keys}

    if all(value is None for value in values.values()):
        return
    if any(value is None for value in values.values()):
        raise RuntimeError("All INITIAL_ADMIN_* variables must be configured together.")

    email = values["INITIAL_ADMIN_EMAIL"].strip().lower()
    name = values["INITIAL_ADMIN_NAME"].strip()
    password = values["INITIAL_ADMIN_PASSWORD"]
    if not email or not name or len(password) < 10:
        raise RuntimeError("Set a valid administrator email/name and a password of at least 10 characters.")

    with app.app_context():
        if User.query.filter_by(role="admin").first():
            print("An administrator already exists; bootstrap skipped.")
            return
        if User.query.filter_by(email=email).first():
            raise RuntimeError("The initial administrator email already belongs to an account.")

        user = User(full_name=name, email=email, role="admin")
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print("Initial administrator created.")


if __name__ == "__main__":
    bootstrap_admin()
