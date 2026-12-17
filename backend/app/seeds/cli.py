"""Repeatable CLI seed script for LearnForge."""

import argparse

from app.core.database import Base, SessionLocal, engine
from app.core.security import hash_password
from app.repositories.user_repository import UserRepository
from app.seeds.seed_runner import seed_user_workspace


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed LearnForge curriculum and DSA data.")
    parser.add_argument("--email", default="surya@learnforge.dev", help="User email to seed")
    parser.add_argument("--name", default="Surya Kumar", help="User full name")
    parser.add_argument("--password", default="LearnForge123!", help="Password if creating user")
    args = parser.parse_args()

    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        repo = UserRepository(db)
        user = repo.get_by_email(args.email)
        if user is None:
            user = repo.create_user(
                email=args.email,
                full_name=args.name,
                hashed_password=hash_password(args.password),
            )
            print(f"Created user {user.email}")
        seed_user_workspace(db, user.id)
        print(f"Seeded roadmap, resources, DSA problems, reminders, and projects for {user.email}")


if __name__ == "__main__":
    main()
