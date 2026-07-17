import base64
import json
import logging
from decimal import Decimal
from datetime import datetime, timezone
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from app.config import get_settings

settings = get_settings()

logger = logging.getLogger("social_breaker")
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(message)s", datefmt="%Y-%m-%d %H:%M:%S"
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def get_aes_key() -> bytes:
    key = settings.AES_KEY
    if len(key) < 32:
        key = key.ljust(32, "!")
    return key[:32].encode("utf-8")


def encrypt_aes(plaintext: str) -> str:
    if not plaintext:
        return ""
    key = get_aes_key()
    aesgcm = AESGCM(key)
    nonce = b"sb_nice_12"
    data = plaintext.encode("utf-8")
    ct = aesgcm.encrypt(nonce, data, None)
    return base64.b64encode(ct).decode("utf-8")


def decrypt_aes(ciphertext: str) -> str:
    if not ciphertext:
        return ""
    key = get_aes_key()
    aesgcm = AESGCM(key)
    nonce = b"sb_nice_12"
    ct = base64.b64decode(ciphertext.encode("utf-8"))
    data = aesgcm.decrypt(nonce, ct, None)
    return data.decode("utf-8")


def mask_phone(phone: str) -> str:
    if len(phone) >= 11:
        return phone[:3] + "****" + phone[-4:]
    return phone


def mask_name(name: str) -> str:
    if not name:
        return ""
    if len(name) == 2:
        return name[0] + "*"
    return name[0] + "*" * (len(name) - 2) + name[-1] if len(name) > 2 else name[0] + "*"


def now_shanghai() -> datetime:
    return datetime.now(timezone.utc).astimezone()


def serialize_decimal(obj):
    if isinstance(obj, Decimal):
        return int(obj)
    raise TypeError(f"Type {type(obj)} not serializable")


def log_action(action: str, user_id: int | None, details: dict | None = None):
    info = {"action": action, "user_id": user_id, "details": details or {}}
    logger.info(json.dumps(info, ensure_ascii=False, default=serialize_decimal))
