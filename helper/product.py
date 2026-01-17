# helper/product.py
from typing import Optional, Dict, Any, List
from sqlalchemy.orm import Session
from fastapi import HTTPException, status
from models.Product import ProductDB, Bid
from datetime import datetime

MAX_REDIS_PRODUCTS = 5

# def refresh_redis_cache(db: Session) -> None:
#     """Refresh Redis cache with top 5 products with most bids"""
#     # Clear all existing Redis products
#     for pk in RedisProduct.all_pks():
#         RedisProduct.delete(pk)
    
#     # Get top 5 products with most bids
#     products = (
#         db.query(ProductDB)
#         .order_by(ProductDB.bids_count.desc(), ProductDB.updated_at.desc())
#         .limit(MAX_REDIS_PRODUCTS)
#         .all()
#     )
    
#     for p in products:
#         redis_product = RedisProduct(
#             pk=str(p.id),
#             name=p.name,
#             brand=p.brand,
#             model=p.model,
#             year=p.year,
#             admin_price=p.admin_price,
#             highest_bid=p.highest_bid,
#             highest_bidder_name=p.highest_bidder_name,
#             highest_bidder_phone=p.highest_bidder_phone,
#             highest_bidder_email=p.highest_bidder_email,
#             bids_count=p.bids_count,
#             quantity=p.quantity,
#             fuel_type=p.fuel_type,
#             transmission=p.transmission,
#             mileage=p.mileage,
#             color=p.color,
#         )
#         redis_product.save()
    
#     print(f"Refreshed Redis cache with {len(products)} products")

def create_product(data: Dict[str, Any], db: Session, admin_id: int) -> ProductDB:
    """Create product - Admin only"""
    # Extract product data
    product_data = {
        "name": data.get("name"),
        "brand": data.get("brand"),
        "model": data.get("model"),
        "year": data.get("year"),
        "admin_price": data.get("admin_price") or data.get("price", 0),
        "quantity": data.get("quantity", 1),
        "fuel_type": data.get("fuel_type"),
        "transmission": data.get("transmission"),
        "mileage": data.get("mileage", 0),
        "color": data.get("color"),
    }
    
    product = ProductDB(**product_data)
    db.add(product)
    db.commit()
    db.refresh(product)
    
    # refresh_redis_cache(db)
    return product

def set_admin_price(product_id: int, price: float, db: Session, admin_id: int) -> ProductDB:
    """Set admin price for product - Admin only"""
    if price <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Price must be positive"
        )
    
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    product.admin_price = price
    db.commit()
    db.refresh(product)
    
    # # Update Redis if product is cached
    # try:
    #     redis_product = RedisProduct.get(str(product_id))
    #     if redis_product:
    #         redis_product.admin_price = price
    #         redis_product.save()
    # except Exception:
    #     pass  # Product not in Redis, that's okay
    
    return product

def place_bid(
    product_id: int, 
    bidder_name: str, 
    bidder_email: str, 
    bidder_phone: str, 
    bid_amount: float, 
    db: Session
) -> Dict[str, Any]:
    """Place a bid on a product - Any user"""
    # Check if product exists
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Check if product is available
    if product.quantity <= 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product is out of stock"
        )
    
    # Get minimum acceptable bid
    min_bid = product.highest_bid if product.highest_bid else product.admin_price
    
    # Validate bid amount
    if bid_amount <= min_bid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, 
            detail=f"Bid must be higher than ${min_bid:.2f}"
        )
    
    # Create bid record
    bid = Bid(
        product_id=product_id,
        bidder_name=bidder_name,
        bidder_email=bidder_email,
        bidder_phone=bidder_phone,
        bid_amount=bid_amount
    )
    
    # Update product with highest bid information
    product.highest_bid = bid_amount
    product.highest_bidder_name = bidder_name
    product.highest_bidder_email = bidder_email
    product.highest_bidder_phone = bidder_phone
    product.bids_count += 1
    product.updated_at = datetime.utcnow()
    
    db.add(bid)
    db.commit()
    db.refresh(product)
    db.refresh(bid)
    
    # refresh_redis_cache(db)
    
    return {
        "message": "Bid placed successfully!",
        "bid_id": bid.id,
        "product_id": product_id,
        "product_name": product.name,
        "bid_amount": bid_amount,
        "is_highest_bid": True,
        "total_bids": product.bids_count
    }

def get_product_bids(product_id: int, db: Session, limit: int = 50, offset: int = 0) -> Dict[str, Any]:
    """Get all bids for a product with pagination"""
    # Check if product exists
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Get total count
    total = db.query(Bid).filter(Bid.product_id == product_id).count()
    
    # Get paginated bids (most recent first)
    bids = (
        db.query(Bid)
        .filter(Bid.product_id == product_id)
        .order_by(Bid.bid_amount.desc())  # Show highest bids first
        .offset(offset)
        .limit(limit)
        .all()
    )
    
    return {
        "product_id": product_id,
        "product_name": product.name,
        "brand": product.brand,
        "model": product.model,
        "admin_price": product.admin_price,
        "current_highest_bid": product.highest_bid,
        "highest_bidder": {
            "name": product.highest_bidder_name,
            "email": product.highest_bidder_email,
            "phone": product.highest_bidder_phone
        } if product.highest_bidder_name else None,
        "total_bids": product.bids_count,
        "bids_count": total,
        "bids": [bid.to_dict() for bid in bids],
        "pagination": {
            "total": total,
            "limit": limit,
            "offset": offset,
            "has_more": (offset + len(bids)) < total
        }
    }

def get_product(product_id: int, db: Session) -> Optional[Dict[str, Any]]:
    # """Get product with caching logic"""
    # try:
    #     # Try Redis first
    #     redis_product = RedisProduct.get(str(product_id))
    #     if redis_product:
    #         # Convert Redis product to dict
    #         product_dict = {
    #             "id": int(redis_product.pk),
    #             "name": redis_product.name,
    #             "brand": redis_product.brand,
    #             "model": redis_product.model,
    #             "year": redis_product.year,
    #             "admin_price": redis_product.admin_price,
    #             "highest_bid": redis_product.highest_bid,
    #             "highest_bidder_name": redis_product.highest_bidder_name,
    #             "highest_bidder_email": redis_product.highest_bidder_email,
    #             "highest_bidder_phone": redis_product.highest_bidder_phone,
    #             "bids_count": redis_product.bids_count,
    #             "quantity": redis_product.quantity,
    #             "fuel_type": redis_product.fuel_type,
    #             "transmission": redis_product.transmission,
    #             "mileage": redis_product.mileage,
    #             "color": redis_product.color,
    #             "in_redis": True  # Flag to indicate it came from Redis
    #         }
    #         return product_dict
    # except Exception:
    #     pass  # Redis failed or product not in Redis
    
    # # Fall back to PostgreSQL
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    if product:
        product_dict = {
            "id": product.id,
            "name": product.name,
            "brand": product.brand,
            "model": product.model,
            "year": product.year,
            "admin_price": product.admin_price,
            "highest_bid": product.highest_bid,
            "highest_bidder_name": product.highest_bidder_name,
            "highest_bidder_email": product.highest_bidder_email,
            "highest_bidder_phone": product.highest_bidder_phone,
            "bids_count": product.bids_count,
            "quantity": product.quantity,
            "fuel_type": product.fuel_type,
            "transmission": product.transmission,
            "mileage": product.mileage,
            "color": product.color,
            "created_at": product.created_at.isoformat() if product.created_at else None,
            "updated_at": product.updated_at.isoformat() if product.updated_at else None,
            "in_redis": False  # Flag to indicate it came from PostgreSQL
        }
        return product_dict
    
    return None

def update_product(product_id: int, data: Dict[str, Any], db: Session, admin_id: int) -> ProductDB:
    """Update product - Admin only"""
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # Update fields
    for field, value in data.items():
        if hasattr(product, field) and field != 'id':
            setattr(product, field, value)
    
    product.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(product)
    
    # refresh_redis_cache(db)
    return product

def delete_product(product_id: int, db: Session, admin_id: int) -> None:
    """Delete product - Admin only"""
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
    
    # # Try to remove from Redis if exists
    # try:
    #     RedisProduct.delete(str(product_id))
    # except Exception:
    #     pass  # Not in Redis, that's okay
    
    db.delete(product)
    db.commit()
    
    # refresh_redis_cache(db)

def list_products(limit: int, offset: int, db: Session) -> Dict[str, Any]:
    """List products with pagination"""
    query = db.query(ProductDB)
    
    total = query.count()
    products = query.offset(offset).limit(limit).all()
    
    product_list = []
    for product in products:
        product_list.append({
            "id": product.id,
            "name": product.name,
            "brand": product.brand,
            "model": product.model,
            "year": product.year,
            "admin_price": product.admin_price,
            "highest_bid": product.highest_bid,
            "bids_count": product.bids_count,
            "quantity": product.quantity,
            "fuel_type": product.fuel_type,
            "transmission": product.transmission,
            "mileage": product.mileage,
            "color": product.color,
            "created_at": product.created_at.isoformat() if product.created_at else None,
        })
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": product_list
    }

def search_products(
    db: Session,
    brand: Optional[str] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    year: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    min_bids: Optional[int] = None,
    max_bids: Optional[int] = None,
    limit: int = 10,
    offset: int = 0,
) -> Dict[str, Any]:
    """Search products with filters"""
    query = db.query(ProductDB)
    
    if brand:
        query = query.filter(ProductDB.brand.ilike(f"%{brand}%"))
    if fuel_type:
        query = query.filter(ProductDB.fuel_type.ilike(f"%{fuel_type}%"))
    if transmission:
        query = query.filter(ProductDB.transmission.ilike(f"%{transmission}%"))
    if year:
        query = query.filter(ProductDB.year == year)
    if min_price is not None:
        query = query.filter(ProductDB.admin_price >= min_price)
    if max_price is not None:
        query = query.filter(ProductDB.admin_price <= max_price)
    if min_bids is not None:
        query = query.filter(ProductDB.bids_count >= min_bids)
    if max_bids is not None:
        query = query.filter(ProductDB.bids_count <= max_bids)
    
    total = query.count()
    products = query.offset(offset).limit(limit).all()
    
    product_list = []
    for product in products:
        product_list.append({
            "id": product.id,
            "name": product.name,
            "brand": product.brand,
            "model": product.model,
            "year": product.year,
            "admin_price": product.admin_price,
            "highest_bid": product.highest_bid,
            "bids_count": product.bids_count,
            "quantity": product.quantity,
            "fuel_type": product.fuel_type,
            "transmission": product.transmission,
            "mileage": product.mileage,
            "color": product.color,
            "created_at": product.created_at.isoformat() if product.created_at else None,
        })
    
    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "data": product_list
    }

def get_top_bidding_products(db: Session, limit: int = 10) -> List[Dict[str, Any]]:
    """Get top products by number of bids"""
    products = (
        db.query(ProductDB)
        .order_by(ProductDB.bids_count.desc(), ProductDB.updated_at.desc())
        .limit(limit)
        .all()
    )
    
    result = []
    for product in products:
        result.append({
            "id": product.id,
            "name": product.name,
            "brand": product.brand,
            "model": product.model,
            "admin_price": product.admin_price,
            "highest_bid": product.highest_bid,
            "bids_count": product.bids_count,
            "highest_bidder": product.highest_bidder_name,
            # "in_redis": RedisProduct.exists(str(product.id))
        })
    
    return result