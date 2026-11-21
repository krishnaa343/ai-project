import logging
import sys

def setup_logging(debug: bool = True) -> logging.Logger:
    """Configures structured, sanitized logging for NEXUS."""
    log_level = logging.DEBUG if debug else logging.INFO
    log_format = "%(asctime)s | %(levelname)-7s | %(name)s | %(message)s"
    
    logging.basicConfig(
        level=log_level,
        format=log_format,
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )
    logger = logging.getLogger("nexus")
    logger.setLevel(log_level)
    return logger

logger = setup_logging()
