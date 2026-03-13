from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+aiomysql://root:wenzheng123@localhost:3306/wenzheng"

    JWT_SECRET_KEY: str = "your-jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080

    WECHAT_APP_ID: str = ""
    WECHAT_APP_SECRET: str = ""

    LLM_PROVIDER: str = "qwen"
    LLM_API_KEY: str = ""
    LLM_API_BASE: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    LLM_MODEL: str = "qwen-plus"
    LLM_VISION_MODEL: str = "qwen-vl-plus"

    UPLOAD_DIR: str = "/opt/app/wenzheng-app/uploads"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}


settings = Settings()
