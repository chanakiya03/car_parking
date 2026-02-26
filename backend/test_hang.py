import sys
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.info("Starting test_hang.py")

print("Importing threading...")
import threading
print("Importing time...")
import time

print("Importing ai_module...")
try:
    import ai_module
    print("ai_module imported")
except Exception as e:
    print(f"ai_module import failed: {e}")

print("Importing ai_module.camera...")
try:
    from ai_module import camera
    print("ai_module.camera imported")
except Exception as e:
    print(f"ai_module.camera import failed: {e}")

print("Importing ai_module.views...")
try:
    from ai_module import views
    print("ai_module.views imported")
except Exception as e:
    print(f"ai_module.views import failed: {e}")

print("All imports finished successfully")
