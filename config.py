import os
from dotenv import load_dotenv
from fastapi.security import OAuth2PasswordBearer

# Load environment variables from .env
load_dotenv()

# Redis config
REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", "")
DECODE_RESPONSES = os.getenv("DECODE_RESPONSES", "True").lower() in ("true", "1", "yes")

# Database config
DATABASE_URL = os.getenv("DATABASE_URL", "")
POOL_PRE_PING = os.getenv("POOL_PRE_PING", "True").lower() in ("true", "1", "yes")

# JWT config
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRES_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES_MINUTES", 30))

# App environment
APP_ENV = os.getenv("APP_ENV", "development")

# OAuth2 scheme
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/admin/login")

