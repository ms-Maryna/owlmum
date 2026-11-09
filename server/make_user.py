from getpass import getpass
import sys
from sqlalchemy import select
import models
from database import Base, SessionLocal, engine
from security import hash_password


def main():
    Base.metadata.create_all(bind=engine)
    username = input("Choose a username: ").strip()
    password = getpass("Choose a password: ")
    if len(password) < 10:
        print("Use at least 10 characters, nothing was saved")
        sys.exit(1)
    if password != getpass("Type the password again: "):
        print("The passwords do not match, nothing was saved")
        sys.exit(1)

    with SessionLocal() as db:
        user = db.execute(
            select(models.User).where(models.User.username == username)
        ).scalars().first()
        if user:
            user.password_hash = hash_password(password)
            print(f"Password changed for {username}")
        else:
            db.add(models.User(username=username, password_hash=hash_password(password)))
            print(f"User {username} created")
        db.commit()


if __name__ == "__main__":
    main()
