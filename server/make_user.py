import asyncio
import os
import sys
from getpass import getpass
from sqlalchemy import select
import models
from database import AsyncSessionLocal, Base, engine
from security import hash_password


async def save_user(username, password):
    os.makedirs("data", exist_ok=True)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as db:
        result = await db.execute(select(models.User).where(models.User.username == username))
        user = result.scalars().first()
        if user:
            user.password_hash = hash_password(password)
            print(f"Password changed for {username}")
        else:
            db.add(models.User(username=username, password_hash=hash_password(password)))
            print(f"User {username} created")
        await db.commit()
    await engine.dispose()


def main():
    username = input("Choose a username: ").strip()
    password = getpass("Choose a password: ")
    if len(password) < 10:
        print("Use at least 10 characters, nothing was saved")
        sys.exit(1)
    if password != getpass("Type the password again: "):
        print("The passwords do not match, nothing was saved")
        sys.exit(1)
    asyncio.run(save_user(username, password))


if __name__ == "__main__":
    main()
