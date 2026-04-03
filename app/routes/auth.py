from sanic import Sanic, response
from sanic.request import Request
from app.db import AsyncSessionLocal
from app.models import User
import bcrypt
import jwt
from app.config import SECRET_KEY
from functools import wraps

app = Sanic("auth_app")

JWT_ALGORITHM = "HS256"

def auth_required(admin_only=False):
    def decorator(f):
        @wraps(f)
        async def decorated(request: Request, *args, **kwargs):
            token = request.headers.get("Authorization")
            if not token:
                return response.json({"error": "Missing token"}, status=401)
            try:
                payload = jwt.decode(token, SECRET_KEY, algorithms=[JWT_ALGORITHM])
            except jwt.InvalidTokenError:
                return response.json({"error": "Invalid token"}, status=401)

            async with AsyncSessionLocal() as session:
                user = await session.get(User, payload["user_id"])
                if not user:
                    return response.json({"error": "User not found"}, status=404)
                if admin_only and not user.is_admin:
                    return response.json({"error": "Admin access required"}, status=403)
                request.ctx.user = user
            return await f(request, *args, **kwargs)
        return decorated
    return decorator

@app.post("/login")
async def login(request: Request):
    data = request.json
    email = data.get("email")
    password = data.get("password")

    async with AsyncSessionLocal() as session:
        user = (await session.execute(
            User.__table__.select().where(User.email==email)
        )).first()
        if not user:
            return response.json({"error": "Invalid credentials"}, status=401)
        user = user[0]  # fetch row
        if not bcrypt.checkpw(password.encode(), user.password.encode()):
            return response.json({"error": "Invalid credentials"}, status=401)
        token = jwt.encode({"user_id": user.id}, SECRET_KEY, algorithm=JWT_ALGORITHM)
        return response.json({"token": token})