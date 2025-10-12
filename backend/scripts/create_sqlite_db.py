from backend.app import app
from backend.extensions import db

if __name__ == '__main__':
    with app.app_context():
        print('Creating sqlite database and tables...')
        db.create_all()
        print('Done')
