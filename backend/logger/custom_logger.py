import os
from datetime import datetime
import logging
import structlog


class CustomLogger:
    # attributes
    # methods
    # constructor (it is a special member method , it was called automatically whenevr you create object)
    # purpose is to initlize th attributes or data
    def __init__(self):
        # 1.create folder
        self.LOG_FOLDER = os.path.join(os.getcwd(), "logs")
        os.makedirs(self.LOG_FOLDER, exist_ok=True)

        # 2.create log file path
        LOG_FILE_NAME = f"{datetime.now().strftime("%m_%d_%Y")}.log"
        self.LOG_FILE_PATH = os.path.join(self.LOG_FOLDER, LOG_FILE_NAME)

    # "C:\Users\Admin\OneDrive\Desktop\ecommerce_bot_9am\backend\logger\custom_logger.py"
    def get_logger(self, name=__file__):

        print("checking file name:", name)
        logger_name = os.path.basename(name)
        print("checking logger name:", logger_name)

        # for file handler
        file_handler = logging.FileHandler(self.LOG_FILE_PATH)
        file_handler.setLevel(logging.INFO)
        file_handler.setFormatter(logging.Formatter("%(message)s"))

        # for console or strem handler
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(logging.Formatter("%(message)s"))

        logging.basicConfig(
            format="[%(asctime)s] %(levelname)s %(name)s (line:%(lineno)d) - %(message)s",
            level=logging.INFO,
            handlers=[file_handler, console_handler]
        )

        # configure structlog for JSON strutured logging

        structlog.configure(
            processors=[
                structlog.processors.TimeStamper(
                    fmt="iso", utc=True, key="timestamp"),
                structlog.processors.add_log_level,
                structlog.processors.EventRenamer(to="event"),
                structlog.processors.JSONRenderer()
            ],
            logger_factory=structlog.stdlib.LoggerFactory(),
            cache_logger_on_first_use=True
        )

        return structlog.get_logger(logger_name)


obj = CustomLogger()
logger = obj.get_logger()

logger.info("i am calling from custom logger")
