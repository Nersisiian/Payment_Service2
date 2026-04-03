from sanic import Blueprint, response
from app.routes.auth import auth_required
from app.db import AsyncSessionLocal
from app.models import User, Account, Payment

users_bp = Blueprint("users", url_prefix="/users")

@users_bp.get("/me")
@auth_required()
async def get_me(request):
    user = request.ctx.user
    return response.json({
        "id": user.id,
        "email": user.email,
        "full_name": user.full_name
    })

@users_bp.get("/accounts")
@auth_required()
async def get_accounts(request):
    user = request.ctx.user
    accounts = [{"id": a.id, "balance": a.balance} for a in user.accounts]
    return response.json(accounts)

@users_bp.get("/payments")
@auth_required()
async def get_payments(request):
    user = request.ctx.user
    payments = [{"id": p.id, "amount": p.amount, "transaction_id": p.transaction_id} for p in user.payments]
    return response.json(payments)

@users_bp.get("/")
@auth_required(admin_only=True)
async def list_users(request):
    async with AsyncSessionLocal() as session:
        result = await session.execute(User.__table__.select())
        users = result.fetchall()
        return response.json([{"id": u.id, "email": u.email, "full_name": u.full_name} for u,_ in users])

@users_bp.post("/")
@auth_required(admin_only=True)
async def create_user(request):
    data = request.json
    email = data["email"]
    password = data["password"]
    full_name = data.get("full_name", "")
    is_admin = data.get("is_admin", 0)

    import bcrypt
    hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()

    async with AsyncSessionLocal() as session:
        new_user = User(email=email, password=hashed_pw, full_name=full_name, is_admin=is_admin)
        session.add(new_user)
        await session.commit()
        return response.json({"id": new_user.id, "email": new_user.email, "full_name": new_user.full_name})