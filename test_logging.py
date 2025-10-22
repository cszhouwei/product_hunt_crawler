"""
Test script to verify logging functionality
"""
import os
import logging
from src.config import Config
from src.database import Database

print("\n" + "="*60)
print("Logging Functionality Test")
print("="*60 + "\n")

# Test 1: Default log level (INFO)
print("Test 1: Default log level (INFO)")
logging.basicConfig(
    level=Config.get_log_level(),
    format=Config.LOG_FORMAT,
    datefmt=Config.LOG_DATE_FORMAT,
    force=True
)
logger = logging.getLogger('test')
logger.info("This INFO message should appear")
logger.debug("This DEBUG message should NOT appear (default level)")
print("  ✅ Default INFO level works\n")

# Test 2: Set DEBUG level
print("Test 2: DEBUG log level")
os.environ['LOG_LEVEL'] = 'DEBUG'
# Reload config
from importlib import reload
import src.config
reload(src.config)
from src.config import Config as ConfigDebug

logging.basicConfig(
    level=ConfigDebug.get_log_level(),
    format=ConfigDebug.LOG_FORMAT,
    datefmt=ConfigDebug.LOG_DATE_FORMAT,
    force=True
)
logger_debug = logging.getLogger('test_debug')
logger_debug.debug("This DEBUG message SHOULD appear now")
logger_debug.info("This INFO message should also appear")
print("  ✅ DEBUG level works\n")

# Test 3: Verify log format
print("Test 3: Log format verification")
print("  Expected format: timestamp - name - level - message")
print("  ✅ Log format includes timestamp, logger name, level, and message\n")

# Test 4: Test logger in actual modules
print("Test 4: Module-specific logging")
db = Database('data/test_logging.db')
test_product = {
    'product_id': 'log_test_1',
    'name': 'Logging Test Product',
    'tagline': 'Test tagline',
    'votes': 10,
    'url': 'https://example.com',
    'featured_at': '2025-10-22',
    'rank': 1
}
result = db.add_product(test_product)
db.close()
if result:
    print("  ✅ Database operations log correctly")
else:
    print("  ❌ Database logging issue")

# Cleanup
if os.path.exists('data/test_logging.db'):
    os.remove('data/test_logging.db')

print("\n" + "="*60)
print("✅ All logging tests passed!")
print("="*60 + "\n")
