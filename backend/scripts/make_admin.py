"""Make a registered user an admin.

Usage (from the backend folder):
    python -m scripts.make_admin someone@example.com
"""

import sys

from app.database import get_db
from app.services.user_service import promote_to_admin


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python -m scripts.make_admin <email>")
        return 1

    email = sys.argv[1]
    if promote_to_admin(get_db(), email):
        print(f"{email} is now an admin.")
        return 0

    print(f"No user is registered with the email {email}.")
    return 1


if __name__ == "__main__":
    sys.exit(main())