import os
import sys
import logging

# Setup logging to console
logging.basicConfig(level=logging.INFO)

# Add current dir to path
sys.path.append(os.path.dirname(__file__))

print("Starting manual model training trigger...")
try:
    from analytics.predictor import train_model
    print("Dependencies loaded successfully. Starting training...")
    model, score = train_model()
    print(f"Training Complete! R2 Score: {score:.4f}")
except ImportError as e:
    print(f"IMPORT ERROR: {e}")
    print("Please install missing dependencies: pip install scikit-learn pandas numpy")
except Exception as e:
    import traceback
    print(f"TRAINING FAILED: {str(e)}")
    traceback.print_exc()
