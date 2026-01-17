from fastapi import APIRouter, HTTPException, Query, Depends
from sqlalchemy.orm import Session
from models.Product import Product, Bid
from helper.product import (
    create_product,
    get_product,
    update_product,
    delete_product,
    list_products,
    search_products,
    set_admin_price,
    place_bid,
    get_product_bids
)
from typing import Optional
from core.admin import get_current_admin
from core.db import get_db
from schema.bid import BidRequest

router = APIRouter(prefix="/api/products", tags=["Products"])

# Public endpoints
@router.get("/{product_id}")
def get(product_id: str, db: Session = Depends(get_db)):
    """Get product details - Public"""
    try:
        product = get_product(int(product_id), db)
        if not product:
            raise HTTPException(status_code=404, detail="Product not found")
        return product
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    except KeyError:
        raise HTTPException(status_code=404, detail="Product not found")

@router.get("/")
def list_(
    limit: int = Query(10, ge=1, le=50),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
):
    """List products - Public"""
    return list_products(limit, offset, db)

@router.get("/search")
def search(
    brand: Optional[str] = None,
    fuel_type: Optional[str] = None,
    transmission: Optional[str] = None,
    year: Optional[int] = None,
    min_price: Optional[float] = None,
    max_price: Optional[float] = None,
    limit: int = 10,
    offset: int = 0,
    db: Session = Depends(get_db),
):
    """Search products - Public"""
    return search_products(
        db=db,
        brand=brand,
        fuel_type=fuel_type,
        transmission=transmission,
        year=year,
        min_price=min_price,
        max_price=max_price,
        limit=limit,
        offset=offset,
    )

@router.post("/{product_id}/bid")
def create_bid(product_id: str, bid_data: BidRequest, db: Session = Depends(get_db)):
    """Place a bid on a product - Public"""
    try:
        result = place_bid(
            product_id=int(product_id),
            bidder_name=bid_data.bidder_name,
            bidder_email=bid_data.bidder_email,
            bidder_phone=bid_data.bidder_phone,
            bid_amount=bid_data.bid_amount,
            db=db
        )
        return result
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.get("/{product_id}/bids")
def get_bids(product_id: str, db: Session = Depends(get_db)):
    """Get all bids for a product - Public"""
    try:
        return get_product_bids(int(product_id), db)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid product ID")

# Admin-only endpoints
@router.post("/")
def create(product: Product, admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    """Create product - Admin only"""
    return create_product(product.dict(), db, admin.id)

@router.put("/{product_id}")
def update(product_id: str, data: Product, admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    """Update product - Admin only"""
    try:
        return update_product(int(product_id), data.dict(), db, admin.id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    except KeyError:
        raise HTTPException(status_code=404, detail="Product not found")

@router.delete("/{product_id}")
def delete(product_id: str, admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    """Delete product - Admin only"""
    try:
        delete_product(int(product_id), db, admin.id)
        return {"status": "deleted"}
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    except KeyError:
        raise HTTPException(status_code=404, detail="Product not found")

@router.put("/{product_id}/admin-price")
def update_admin_price(product_id: str, price: float, admin = Depends(get_current_admin), db: Session = Depends(get_db)):
    """Set admin price for product - Admin only"""
    try:
        return set_admin_price(int(product_id), price, db, admin.id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid product ID")
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))