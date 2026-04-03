import asyncio
from app.db import engine, Base, AsyncSessionLocal
from app.models import User, Account
import bcrypt

async def init_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)

    async with AsyncSessionLocal() as session:
        hashed_user_pw = bcrypt.hashpw("user123".encode(), bcrypt.gensalt()).decode()
        hashed_admin_pw = bcrypt.hashpw("admin123".encode(), bcrypt.gensalt()).decode()

        test_user = User(email="user@test.com", password=hashed_user_pw, full_name="Test User")
        test_admin = User(email="admin@test.com", password=hashed_admin_pw, full_name="Admin User", is_admin=1)
        session.add_all([test_user, test_admin])
        await session.commit()

        test_account = Account(user_id=test_user.id, balance=0)
        session.add(test_account)
        await session.commit()

if __name__ == "__main__":
    asyncio.run(init_db())