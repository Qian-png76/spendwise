from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # 这里的变量名必须和你 .env 里的一模一样
    DATABASE_URL: str
    SECRET_KEY: str
    ENV: str = "dev"  # 默认值是 dev

    # 告诉 pydantic 去读名为 ".env" 的文件
    model_config = SettingsConfigDict(env_file=".env")

# 实例化一下，这样别的文件只要 from app.config import settings 就能直接用
settings = Settings()