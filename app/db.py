from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.config import settings

# 1. 创建数据库引擎 (Engine)
# pool_pre_ping=True 是个好习惯，如果数据库断开了，它会自动重连
engine = create_engine(settings.DATABASE_URL, pool_pre_ping=True)

# 2. 创建会话工厂 (SessionLocal)
# autocommit=False 和 autoflush=False 是固定套路，代表我们自己手动控制什么时候保存
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# 3. 创建 Base 类
# 后面写 models.py 时，每个表都要继承这个 Base
Base = declarative_base()

# 4. 依赖注入函数 (get_db)
# 每次有 API 请求过来，它会打开数据库连接，请求结束后自动关闭
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()