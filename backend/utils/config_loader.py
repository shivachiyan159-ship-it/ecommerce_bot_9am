import os
from pathlib import Path
from backend.logger import GLOBAL_LOGGER as log
import yaml

from dotenv import load_dotenv

load_dotenv()  # load alle nvs into python env


def _project_root():
    rootpath = Path(__file__).resolve().parents[2]
    # "C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am"

    # C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am\backend\utils\config_loader.py
    return rootpath


def load_config(config_path: str = None):
    confpath = os.getenv("config_apth")  # "backend/config/config.yaml"
    # C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am\backend\config\config.yaml

    if config_path is None:
        config_path = confpath

    path = Path(config_path)

    if not path.is_absolute():
        # C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am\backend\config\config.yaml
        path = _project_root()/path

    log.info(f"current config path : {path}")

    if not path.exists():
        raise FileNotFoundError("config yaml fiel not found")

    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


# result = load_config()
# print("="*70)
# print(result)
