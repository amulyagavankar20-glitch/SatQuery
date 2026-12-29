"""Compatibility re-export; application code should import backend.logger."""

from backend.logger import logger, logging


if __name__ == "__main__":
    logger.info("SatQuery logging initialized.")