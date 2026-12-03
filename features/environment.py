"""Behave lifecycle hooks for browser initialization and cleanup."""

from conftest import create_chrome_driver
from utils.logger import get_logger

logger = get_logger("behave_env")


def before_scenario(context, scenario):
    """Initialize Chrome WebDriver before each UI BDD scenario."""
    logger.info("Старт BDD-сценарію: %s", scenario.name)
    context.driver = create_chrome_driver()


def after_scenario(context, scenario):
    """Always close WebDriver after each BDD scenario."""
    if hasattr(context, "driver") and context.driver is not None:
        context.driver.quit()
    logger.info("Завершено BDD-сценарій: %s (status=%s)", scenario.name, scenario.status)
