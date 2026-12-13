import os
from dotenv import load_dotenv

load_dotenv()

DEBUG = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes", "on")

BASE_WIDTH = 640
BASE_HEIGHT = 360

DEFAULT_LANGUAGE = "en"

TARGET_FPS = 60