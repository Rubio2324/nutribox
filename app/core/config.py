import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    def __init__(self):
        self.ENV = os.getenv("ENV", "development")
        
        # Usar PostgreSQL en producción, SQLite en desarrollo
        if self.ENV == "production":
            self.DATABASE_URL = os.getenv("DATABASE_URL")
        else:
            self.DATABASE_URL = "sqlite:///./nutribox.db"
    
    @property
    def SYNC_DATABASE_URL(self):
        if self.ENV == "production":
            return self.DATABASE_URL.replace("postgresql", "postgresql")
        return self.DATABASE_URL

settings = Settings()
