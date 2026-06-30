import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'seedpulse-secret-prod-192831')
    
    # Defaults to local SQLite if DATABASE_URL (Supabase PostgreSQL connection string) is not supplied
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or 'sqlite:///seedpulse_prod.db'
    
    # Solve common issue where Heroku/some platforms provide 'postgres://' instead of 'postgresql://'
    if SQLALCHEMY_DATABASE_URI.startswith("postgres://"):
        SQLALCHEMY_DATABASE_URI = SQLALCHEMY_DATABASE_URI.replace("postgres://", "postgresql://", 1)
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # External API Keys
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    
    # Twilio/SMS API Gateways
    TWILIO_ACCOUNT_SID = os.environ.get('TWILIO_ACCOUNT_SID')
    TWILIO_AUTH_TOKEN = os.environ.get('TWILIO_AUTH_TOKEN')
    TWILIO_NUMBER = os.environ.get('TWILIO_NUMBER')
