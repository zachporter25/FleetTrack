
import hashlib
import hmac
import secrets


class Staff:

    def __init__(
        self,
        staff_id,
        name,
        username,
        password=None,
        role=None,
        salt=None,
        password_hash=None
    ):
        self.staff_id = staff_id
        self.name = name
        self.username = username.strip()
        self.role = role

        if password_hash is not None and salt is not None:
            self.salt = salt
            self.password_hash = password_hash
        elif password is not None:
            self.salt = secrets.token_hex(16)
            self.password_hash = self._hash_password(password)
        else:
            raise ValueError("A password or existing password hash is required.")

    def _hash_password(self, password):
        return hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            bytes.fromhex(self.salt),
            600000
        ).hex()

    def verify_password(self, password):
        entered_hash = self._hash_password(password)

        return hmac.compare_digest(
            self.password_hash,
            entered_hash
        )

    def __str__(self):
        return (
            f"Staff ID: {self.staff_id}\n"
            f"Name: {self.name}\n"
            f"Username: {self.username}\n"
            f"Role: {self.role}\n"
        )
