# create engine and session for database interactions
from sqlalchemy import create_engine


from sqlalchemy.orm import sessionmaker


from core.config import settings    

# Create the database engine using the connection string from settings
engine = create_engine(settings.database_url)

# Create a configured "Session" class

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()