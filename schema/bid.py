from dataclasses import dataclass, field
from typing import Optional
import re
from datetime import datetime

# Simple email validator
def is_valid_email(email: str) -> bool:
    return re.match(r"[^@]+@[^@]+\.[^@]+", email) is not None

# Simple phone validator
def is_valid_phone(phone: str) -> bool:
    stripped = phone.replace("+", "").replace(" ", "").replace("-", "")
    return stripped.isdigit()

@dataclass
class BidRequest:
    bidder_name: str
    bidder_email: str
    bidder_phone: str
    bid_amount: float

    def __post_init__(self):
        if not is_valid_email(self.bidder_email):
            raise ValueError(f"Invalid email: {self.bidder_email}")
        if not is_valid_phone(self.bidder_phone):
            raise ValueError(f"Invalid phone number: {self.bidder_phone}")
        if self.bid_amount <= 0:
            raise ValueError("Bid amount must be positive")

@dataclass
class BidResponse:
    id: int
    product_id: int
    bidder_name: str
    bidder_email: str
    bidder_phone: str
    bid_amount: float
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())
