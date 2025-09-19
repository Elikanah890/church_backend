import logging

# Create a logger object
logger = logging.getLogger("count_backend")
logger.setLevel(logging.INFO)

# Console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.INFO)

# Formatter
formatter = logging.Formatter("%(asctime)s - %(name)s - %(levelname)s - %(message)s")
console_handler.setFormatter(formatter)

# Add handler to logger
logger.addHandler(console_handler)

# Usage:
# from app.utils.logger import logger
# logger.info("This is an info message")
# logger.error("This is an error message")
