from dataclasses import dataclass


@dataclass(slots=True)
class User:
    id: int
    username: str
    password_hash: str
    role: str
    first_login: bool
    active: bool
