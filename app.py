from flask import Flask
from flask_session import Session
from auth.routes import auth_bp, bcrypt
from products.routes import products_bp
from config import SECRET_KEY

app = Flask(__name__)
app.secret_key = SECRET_KEY
app.config["SESSION_PERMANENT"] = False
app.config["SESSION_TYPE"] = "filesystem"
Session(app)

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(products_bp)

# Init bcrypt for auth
bcrypt.init_app(app)

if __name__ == "__main__":
    app.run(debug=True)
