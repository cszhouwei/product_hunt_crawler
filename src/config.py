"""
Configuration management
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Application configuration"""

    # Product Hunt API credentials (optional)
    PRODUCT_HUNT_API_KEY = os.getenv('PRODUCT_HUNT_API_KEY', '')
    PRODUCT_HUNT_API_SECRET = os.getenv('PRODUCT_HUNT_API_SECRET', '')

    # Database configuration
    DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/products.db')

    # Scheduler configuration
    SCHEDULE_HOUR = int(os.getenv('SCHEDULE_HOUR', 9))
    SCHEDULE_MINUTE = int(os.getenv('SCHEDULE_MINUTE', 0))

    # Logging configuration
    LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_DATE_FORMAT = '%Y-%m-%d %H:%M:%S'

    @classmethod
    def get_log_level(cls):
        """Get logging level"""
        levels = {
            'DEBUG': 10,
            'INFO': 20,
            'WARNING': 30,
            'ERROR': 40,
            'CRITICAL': 50
        }
        return levels.get(cls.LOG_LEVEL.upper(), 20)
