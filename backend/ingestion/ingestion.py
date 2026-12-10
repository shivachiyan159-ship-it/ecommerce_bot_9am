from backend.logger import GLOBAL_LOGGER as log
from backend.utils.config_loader import load_config


def docuemntread():
    try:
        log.info("docuemnet reading started")
        # to read docs
        log.info("docuemnet reading completed")
        result = load_config()
        embedmodel = result["embedding_model"]["huggingface"]["model_name"]
        print(embedmodel)
    except Exception as e:
        log.error(f"got error while reading documne {str(e)}")


docuemntread()
