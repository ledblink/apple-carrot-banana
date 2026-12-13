import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent.parent

ENV_PATH = ROOT_DIR / ".env"
load_dotenv(ENV_PATH, override=True)

DEBUG = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes", "on")

BASE_WIDTH = 640
BASE_HEIGHT = 360

DEFAULT_LANGUAGE = "en"

TARGET_FPS = 60

CONFIG_PATH = ROOT_DIR / "config.json"