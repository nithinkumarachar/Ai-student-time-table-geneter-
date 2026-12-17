import os

class Settings:
    PROJECT_NAME = "SmartStudy AI Pro"
    VERSION = "1.0.0"
    API_PREFIX = "/api/v1"

    ENVIRONMENT = os.getenv("ENVIRONMENT", "development").lower()
    SECRET_KEY = os.getenv("SECRET_KEY") or "development-secret-change-before-deployment"

    if ENVIRONMENT == "production" and not os.getenv("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY must be configured in production.")

    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 10080

    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./smartstudy.db")


settings = Settings()
