"""
Password hashing/verification helpers.
Isko backend/auth.py ke naam se save karo (database.py ke sath wali jagah).

Note: passlib ki jagah seedha 'bcrypt' library use ki hai, kyunki passlib
ka naye bcrypt versions ke saath compatibility issue hai (known bug).
"""

import bcrypt


def hash_password(plain_password: str) -> str:
    """Signup ke waqt password ko hash karne ke liye."""
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Login ke waqt user ka diya hua password DB wale hash se match karne ke liye."""
    return bcrypt.checkpw(
        plain_password.encode("utf-8"),
        hashed_password.encode("utf-8")
    )