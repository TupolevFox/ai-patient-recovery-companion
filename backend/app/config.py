from typing import Literal
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
    app_env: Literal["development", "test", "production"] = "development"
    database_url: str = "postgresql+psycopg://companion:companion_local@127.0.0.1:55432/companion"
    dev_auth_enabled: bool = False
    dev_api_token: str = ""
    allowed_hosts: list[str] = ["localhost", "127.0.0.1", "testserver"]

    @model_validator(mode="after")
    def restrict_development_auth(self):
        if self.app_env == "production":
            raise ValueError("Production is disabled until a verified authentication provider is implemented.")
        if self.dev_auth_enabled and len(self.dev_api_token) < 32:
            raise ValueError("Development authentication requires a token of at least 32 characters.")
        return self
