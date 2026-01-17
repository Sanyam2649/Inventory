from dataclasses import dataclass
from typing import Optional
import re

# Simple email validator
def is_valid_email(email: str) -> bool:
    return re.match(r"[^@]+@[^@]+\.[^@]+", email) is not None

@dataclass
class AdminCreateRequest:
    email: str
    password: str

    def __post_init__(self):
        if not is_valid_email(self.email):
            raise ValueError(f"Invalid email: {self.email}")
        if not self.password:
            raise ValueError("Password cannot be empty")

@dataclass
class AdminResponse:
    id: int
    email: str

@dataclass
class AdminLoginRequest:
    email: str
    password: str

    def __post_init__(self):
        if not is_valid_email(self.email):
            raise ValueError(f"Invalid email: {self.email}")
        if not self.password:
            raise ValueError("Password cannot be empty")

@dataclass
class AdminTokenResponse:
    access_token: str
    token_type: str = "bearer"
