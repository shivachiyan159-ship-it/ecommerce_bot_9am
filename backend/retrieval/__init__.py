

from backend.logger import GLOBAL_LOGGER as log


def chatquery():
    try:
        log.info("retreival started")
        # to read docs
        log.info("retrieval completed")
    except Exception as e:
        log.error(f"got error while doing retriecval {str(e)}")
