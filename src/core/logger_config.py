# import logging module to set up logging for the application
import logging

# Configure logging settings

def setup_logging(log_level:str = "INFO"):
    logging.basicConfig(
        level=getattr(logging, log_level.upper(), logging.INFO),
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    )

 # Return a logger object for a specific file/module
def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)   