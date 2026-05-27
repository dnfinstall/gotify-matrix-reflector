import os
from dataclasses import dataclass, field
from urllib.parse import urlparse


@dataclass
class Settings:
    GOTIFY_URL = os.environ.get("GOTIFY_URL", default="127.0.0.1")
    GOTIFY_PORT = os.environ.get("GOTIFY_PORT", default=80)
    GOTIFY_WS_SEC = os.environ.get("GOTIFY_WS_SEC", default="True") == "True"
    GOTIFY_HTTP_SEC = os.environ.get("GOTIFY_HTTP_SEC", default="True") == "True"
    GOTIFY_DENY_APPS = os.environ.get("GOTIFY_DENY_APPS", default="")
    GOTIFY_CLIENT_TOKEN = os.environ.get("GOTIFY_CLIENT_TOKEN", default="")
    GOTIFY_CLIENT_APP = os.environ.get("GOTIFY_CLIENT_APP", default="")
    MATRIX_SERVER = os.environ.get("MATRIX_SERVER", default="")
    MATRIX_BOT_USER = os.environ.get("MATRIX_BOT_USER", default="")
    MATRIX_BOT_PASS = os.environ.get("MATRIX_BOT_PASS", default="")
    MATRIX_ROOM_NAME = os.environ.get("MATRIX_ROOM_NAME", default="")
    SSO_SERVER = os.environ.get("SSO_SERVER", default="")
    MATRIX_BOT_ID: str = field(init=False, repr=True)

    def __post_init__(self):
        domain = urlparse(self.MATRIX_SERVER).netloc
        self.MATRIX_BOT_ID = f"@{self.MATRIX_BOT_USER}:{domain}"


config = Settings()
