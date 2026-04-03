from sanic import Blueprint, response
from app.routes.auth import auth_required

accounts_bp = Blueprint("accounts", url_prefix="/admin/accounts")

@accounts_bp.get("/")
@auth_required(admin_only=True)
async def list_all_accounts(request):
    user = request.ctx.user
    result = []
    for a in user.accounts:
        result.append({"account_id": a.id, "balance": a.balance})
    return response.json(result)