from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    DATABASE_URL: str = "mysql+aiomysql://root:wenzheng123@localhost:3306/wenzheng"

    JWT_SECRET_KEY: str = "your-jwt-secret-key-change-in-production"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 10080

    # 多租户
    DEFAULT_TENANT: str = "zhiyikang"

    # 微信小程序凭据（按租户）：zhiyikang 复用旧字段，其余租户用带后缀的字段
    WECHAT_APP_ID: str = ""
    WECHAT_APP_SECRET: str = ""
    WECHAT_APP_ID_XIAOYERUCHU: str = ""
    WECHAT_APP_SECRET_XIAOYERUCHU: str = ""

    def wechat_credentials(self, tenant: str) -> tuple[str, str]:
        """按租户返回 (appid, secret)。未知租户回退到默认租户凭据。"""
        mapping = {
            "zhiyikang": (self.WECHAT_APP_ID, self.WECHAT_APP_SECRET),
            "xiaoyeruchu": (self.WECHAT_APP_ID_XIAOYERUCHU, self.WECHAT_APP_SECRET_XIAOYERUCHU),
        }
        return mapping.get(tenant, (self.WECHAT_APP_ID, self.WECHAT_APP_SECRET))

    LLM_PROVIDER: str = "qwen"
    LLM_API_KEY: str = ""
    LLM_API_BASE: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    LLM_MODEL: str = "qwen-plus"
    LLM_VISION_MODEL: str = "qwen-vl-plus"

    UPLOAD_DIR: str = "/opt/app/wenzheng-app/uploads"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()
