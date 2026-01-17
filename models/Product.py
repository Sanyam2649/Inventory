# models/Product.py
from redis_om import HashModel, Field
from redisDB import redis
from typing import Optional
from models.Base import Base
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

class Product(HashModel):
    name: str = Field(index=True)
    brand: str = Field(index=True)
    model: str = Field(index=True)
    year: int = Field(index=True)
    admin_price: float
    highest_bid: Optional[float] = Field(default=None, index=True)
    highest_bidder_name: Optional[str] = Field(default=None, index=True)
    highest_bidder_phone: Optional[str] = Field(default=None, index=True)
    highest_bidder_email: Optional[str] = Field(default=None, index=True)
    quantity: int
    fuel_type: str = Field(index=True)
    transmission: str = Field(index=True)
    mileage: float
    color: Optional[str] = Field(default=None, index=True)
    bids_count: int = Field(default=0, index=True) 

    class Meta:
        database = redis

class ProductDB(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    brand = Column(String(100), nullable=False)
    model = Column(String(100), nullable=False)
    year = Column(Integer, nullable=False)
    admin_price = Column(Float, nullable=False)
    highest_bid = Column(Float, nullable=True)
    highest_bidder_name = Column(String(100), nullable=True)
    highest_bidder_phone = Column(String(20), nullable=True)
    highest_bidder_email = Column(String(100), nullable=True)
    bids_count = Column(Integer, default=0)  # Track number of bids
    quantity = Column(Integer, nullable=False)
    fuel_type = Column(String(50), nullable=False)
    transmission = Column(String(50), nullable=False)
    mileage = Column(Float, nullable=False)
    color = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    # Relationship to bids
    bids = relationship("Bid", back_populates="product", cascade="all, delete-orphan")

class Bid(Base):
    __tablename__ = "bids"
    
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    bidder_name = Column(String(100), nullable=False)
    bidder_email = Column(String(100), nullable=False)
    bidder_phone = Column(String(20), nullable=False)
    bid_amount = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    product = relationship("ProductDB", back_populates="bids")
    
    def to_dict(self):
        """Convert Bid instance to dictionary"""
        return {
            "id": self.id,
            "product_id": self.product_id,
            "bidder_name": self.bidder_name,
            "bidder_email": self.bidder_email,
            "bidder_phone": self.bidder_phone,
            "bid_amount": self.bid_amount,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }