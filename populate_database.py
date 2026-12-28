import os

from factory import db
from main import app
from models import User
from sqlalchemy import select


def populate_admin_user():
    admin_email = os.getenv("ADMIN_EMAIL")
    admin_password = os.getenv("ADMIN_PASSWORD")

    if not admin_email or not admin_password:
        print("Set ADMIN_EMAIL and ADMIN_PASSWORD in the .env file.")
        return

    existing_user = db.session.scalars(
        select(User).filter_by(email=admin_email)
    ).first()

    if existing_user is None:
        existing_user = User(email=admin_email)
        db.session.add(existing_user)

    existing_user.password = admin_password
    db.session.commit()

    print(f"Admin user ready: {admin_email}")


if __name__ == "__main__":
    with app.app_context():
        populate_admin_user()
