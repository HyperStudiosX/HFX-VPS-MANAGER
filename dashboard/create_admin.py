from getpass import getpass

from dashboard import database
from dashboard.security import hash_password


def main() -> None:
    database.initialize_dashboard_database()

    username = input("Admin username: ").strip()
    email = input("Admin email: ").strip().lower()

    if len(username) < 3:
        raise SystemExit("Username must be at least 3 characters.")

    password = getpass("Admin password (minimum 8 characters): ")
    confirm_password = getpass("Confirm password: ")

    if len(password) < 8:
        raise SystemExit("Password must be at least 8 characters.")

    if password != confirm_password:
        raise SystemExit("Passwords do not match.")

    try:
        account_id = database.create_account(
            username=username,
            email=email,
            password_hash=hash_password(password),
            role="admin",
        )
    except Exception as exc:
        raise SystemExit(f"Could not create admin account: {exc}") from exc

    print(f"Admin account created. Account ID: {account_id}")


if __name__ == "__main__":
    main()
