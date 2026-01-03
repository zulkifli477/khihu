"""
Main entry point for Medical AI CDSS
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from scripts.infer import main as infer_main

if __name__ == "__main__":
    # Run inference by default
    # Can be extended to support CLI arguments for train/evaluate/infer
    infer_main()

