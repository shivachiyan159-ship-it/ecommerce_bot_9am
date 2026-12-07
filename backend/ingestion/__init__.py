
from backend.logger import GLOBAL_LOGGER as log


def docuemntread():
    try:
        log.info("docuemnet reading started")
        # to read docs
        log.info("docuemnet reading completed")
    except Exception as e:
        log.error(f"got error while reading documne {str(e)}")
