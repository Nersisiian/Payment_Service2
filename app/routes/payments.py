from sanic import Blueprint, response
from app.db import AsyncSessionLocal
from app.models import User, Account, Payment
from app.utils import verify_signature

payments_bp = Blueprint("payments", url_prefix="/payments")

@payments_bp.post("/webhook")
async def payment_webhook(request):
    data = request.json
    if not verify_signature(data):
        return response.json({"error": "Invalid signature"}, status=400)

    transaction_id = data["transaction_id"]
    user_id = data["user_id"]
    account_id = data["account_id"]
    amount = data["amount"]

    async with AsyncSessionLocal() as session:
        existing = await session.execute(Payment.__table__.select().where(Payment.transaction_id==transaction_id))
        if existing.first():
            return response.json({"status": "Transaction already processed"})

        user = await session.get(User, user_id)
        if not user:
            return response.json({"error": "User not found"}, status=404)

        account = await session.get(Account, account_id)
        if not account:
            account = Account(id=account_id, user_id=user_id, balance=0)
            session.add(account)
            await session.commit()

        payment = Payment(transaction_id=transaction_id, user_id=user_id, account_id=account.id, amount=amount)
        session.add(payment)
        account.balance += amount
        await session.commit()

        return response.json({"status": "ok", "new_balance": account.balance})