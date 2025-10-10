#config.py
import os
from datetime import timedelta
from dotenv import load_dotenv

# Load .env from project root (if present). This makes local development easier.
load_dotenv()


class Config:
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', 'mysql+pymysql://root:123456789@localhost:3307/synapse_example')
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
