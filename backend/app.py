from flask import Flask
from flask_migrate import Migrate
from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from .config import Config

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app, resources={r"/*": {"origins": "http://localhost:3000"}}, supports_credentials=True)
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)

    # import models to register with SQLAlchemy
    from .models import usuario, sala, tarea, usuario_sala

    # register blueprints
    from .routes import auth, tarea as tarea_bp, sala as sala_bp
    app.register_blueprint(auth.auth_bp, url_prefix="/auth")
    app.register_blueprint(tarea_bp.tarea_bp, url_prefix="/tarea")
    app.register_blueprint(sala_bp.sala_bp, url_prefix="/sala")

    @app.route("/")
    def index():
        return {"message":"Synapse backend running"}

    return app

app = create_app()

if __name__ == '__main__':
    app.run(port=5000, debug=True)
