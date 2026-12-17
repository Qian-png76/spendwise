import secrets
from passlib.context import CryptContext

# bcrypt 配置：用 bcrypt 算法，cost factor 默认 12
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    # bcrypt 只处理前 72 bytes，超过会被静默截断
    # 我们直接拒绝，避免安全问题
    if len(password.encode("utf-8")) > 72:
        raise ValueError("Password must be at most 72 bytes long")
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    if len(plain_password.encode("utf-8")) > 72:
        return False
    return pwd_context.verify(plain_password, hashed_password)


def generate_session_token() -> str:
    # 生成 32 bytes 的密码学安全随机数，转成 64 个 hex 字符
    return secrets.token_hex(32)