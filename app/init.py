from sanic import Sanic
from app.routes.auth import app as auth_app
from app.routes.users import users_bp
from app.routes.payments import payments_bp
from app.routes.accounts import accounts_bp

app = Sanic("PaymentServiceApp")
app.blueprint(users_bp)
app.blueprint(payments_bp)
app.blueprint(accounts_bp)
app.blueprint(auth_app)