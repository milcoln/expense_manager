import logging
import os


def setup_logger(name, log_file=None, level=logging.DEBUG):
    if log_file is None:
        log_file = os.path.join(os.path.dirname(__file__), 'server.log')

    logger = logging.getLogger(name)
    logger.setLevel(level)

    if not logger.handlers:
        file_handler = logging.FileHandler(log_file)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger
