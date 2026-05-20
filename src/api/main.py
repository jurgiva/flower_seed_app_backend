# FastAPI is the main application class
from fastapi import FastAPI

# Importing the settings from the config module
from core.config import settings  
from core.logger_config import setup_logging, get_logger


setup_logging(settings.log_level)
logger = get_logger(__name__)
logger.info("Starting Flower Seed Price App")

# Importing API routes for health checks and seed price operations
from api.routes.health import router as health_router
from api.routes.seed_prices import router as seed_price_router

# import Base and engine for database setup

from db.base import Base
from db.session import engine

# Create an instance of FastAPI with the title and version from settings
app = FastAPI(title="Flower Seed Price App", version="1.0.0.")

# Create the database tables
Base.metadata.create_all(bind=engine)


# Include the API routes
app.include_router(health_router, tags=["Health"])
app.include_router(seed_price_router, prefix="/seed-prices", tags=["Seed Prices"])