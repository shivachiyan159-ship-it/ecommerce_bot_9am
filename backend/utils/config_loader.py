import os

from dotenv import load_dotenv


def load_config(config_path: str = None):
    load_dotenv()  # load alle nvs into python env
    confpath = os.getenv("config_apth")  # "backend/config/config.yaml"
    print(confpath)

    if config_path is None:
        config_path = confpath


load_config("backend/config/config.yaml")
