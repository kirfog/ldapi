import os

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    LDAP_SERVER: str = "127.0.0.1"
    USER_DN: str = "cn=admin,dc=domain,dc=com"
    PASSWORD: str | int = "12345"
    SEARCH_BASE: str = "dc=domain,dc=com"

    GOSA_MAIL: str = "mail.domain.com"

    SAMBA_SID: str = "S-1-5-21-4131831116-1822871472-1861548575"
    SAMBA_GROUP: str = "1000"

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env")
    )


settings = Settings()
