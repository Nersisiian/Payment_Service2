import hashlib
from app.config import SECRET_KEY

def generate_signature(data: dict) -> str:
    keys = sorted(k for k in data if k != "signature")
    concat_str = "".join(str(data[k]) for k in keys) + SECRET_KEY
    return hashlib.sha256(concat_str.encode()).hexdigest()

def verify_signature(data: dict) -> bool:
    return data.get("signature") == generate_signature(data)