from flask import Flask
from app.config import Config
from app.extensions import db, migrate, login_manager
from app.routes import main, auth, product, cart, admin

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # Register blueprints
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp, url_prefix='/auth')
    app.register_blueprint(product.bp, url_prefix='/products')
    app.register_blueprint(cart.bp, url_prefix='/cart')
    app.register_blueprint(admin.bp, url_prefix='/admin')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)