import logging
import os



os.makedirs("logs", exist_ok=True)


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    handlers=[
        logging.StreamHandler(),                       
        logging.FileHandler("logs/app.log")             
    ]
)

def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
