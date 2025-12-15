from datetime import timedelta
import os

class Config:
    JWT_SECRET_KEY      = os.getenv("JWT_SECRET_KEY", "change-me-secret")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=10)
