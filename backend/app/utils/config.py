import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
    ENVIRONMENT = os.getenv("ENVIRONMENT", "development")
    DEBUG = os.getenv("DEBUG", "True") == "True"
    
    # Data paths
    DATA_DIR = "data"
    POLICIES_CSV = f"{DATA_DIR}/policies.csv"
    EMAILS_CSV = f"{DATA_DIR}/emails.csv"
    CALENDAR_CSV = f"{DATA_DIR}/calendar.csv"
    TEAMS_CSV = f"{DATA_DIR}/teams.csv"
    BROKER_APP_CSV = f"{DATA_DIR}/broker_app.csv"

config = Config()
