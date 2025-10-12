#config.py
import os
from datetime import timedelta
from dotenv import load_dotenv

# Load .env from project root (if present). This makes local development easier.
load_dotenv()


class Config:
    # Prefer explicit DATABASE_URL env var (production). If not present, fall back
    # to a lightweight SQLite database in the backend folder to make local
    # development and testing easier.
    database_url = os.getenv('DATABASE_URL')
    if database_url and database_url.strip():
        SQLALCHEMY_DATABASE_URI = database_url
    else:
        # use sqlite file next to config.py
        db_path = os.path.join(os.path.dirname(__file__), 'dev.sqlite')
        SQLALCHEMY_DATABASE_URI = f'sqlite:///{db_path}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.getenv('SECRET_KEY', 'supersecretkey')
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwtsecretkey')

    # JWT expiry (in minutes) - defaults to 60 minutes in non-prod
    try:
        jwt_minutes = int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES_MINUTES', '60'))
    except Exception:
        jwt_minutes = 60
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(minutes=jwt_minutes)

    # Google OAuth credentials (set in environment)
    GOOGLE_OAUTH_CLIENT_ID = os.getenv('GOOGLE_OAUTH_CLIENT_ID')
    GOOGLE_OAUTH_CLIENT_SECRET = os.getenv('GOOGLE_OAUTH_CLIENT_SECRET')
    # For development only: allow OAuth over HTTP (insecure). Set to '1' in dev env
    OAUTHLIB_INSECURE_TRANSPORT = os.getenv('OAUTHLIB_INSECURE_TRANSPORT', '1')
