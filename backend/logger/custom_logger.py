import os
from datetime import datetime
import logging


class CustomLogger:
    # attributes
    # methods
    # constructor (it is a special member method , it was called automatically whenevr you create object)
    # purpose is to initlize th attributes or data
    def __init__(self):
        # 1.create folder
        self.LOG_FOLDER = os.path.join(os.getcwd, "logs")
        os.makedirs(self.LOG_FOLDER, exist_ok=True)

        # 2.create log file path
        LOG_FILE_NAME = f"{datetime.now().strftime("%m_%d_%Y")}.log"
        self.LOG_FILE_PATH = os.path.join(self.LOG_FOLDER, LOG_FILE_NAME)

    def get_logger(self):

        logging.basicConfig(
            filename=self.LOG_FILE_PATH,
            format="[%(asctime)s] %(levelname)s %(name)s (line:%(lineno)d) - %(message)s",
            level=logging.INFO
        )


obj = CustomLogger()
