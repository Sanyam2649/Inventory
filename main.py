from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
# import config
from models.Base import Base
from inventoryDB import engine
from api.Admin import router as admin_router
from api.product import router as product_router


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Car Bidding API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(admin_router)
app.include_router(product_router)

@app.get("/")
def root():
    return {"message": "Car Bidding API", "version": "1.0.0"}