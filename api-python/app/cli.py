"""Creates a user from the command line (for example, the first administrator).

Usage: python -m app.cli --email admin@example.com --role admin
The password is asked for in the terminal or read from the USER_PASSWORD variable.
"""

from __future__ import annotations

import argparse
import getpass
import os

from app.db import SessionLocal
from app.repositories import users as repo
from app.services.security import hash_password


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--email", required=True)
    parser.add_argument("--role", choices=["admin", "user"], default="user")
    args = parser.parse_args()
    password = os.environ.get("USER_PASSWORD") or getpass.getpass("Password: ")
    with SessionLocal() as session:
        if repo.by_email(session, args.email) is not None:
            print("There is already a user with that email.")
            return
        repo.create(session, args.email, hash_password(password), args.role)
    print(f"User {args.email} created with the role {args.role}.")


if __name__ == "__main__":
    main()
