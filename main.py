#!/usr/bin/env python3
"""
Payload Generator Tool - Main Entry Point

A GUI-based payload generator for security testing and penetration testing.
Provides categorized attack payloads with customization options.
"""

import sys
import os

# Add the current directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.app import PayloadGeneratorApp

def main():
    """Main entry point for the Payload Generator Tool."""
    try:
        app = PayloadGeneratorApp()
        app.run()
    except KeyboardInterrupt:
        print("\nApplication terminated by user.")
        sys.exit(0)
    except Exception as e:
        print(f"Fatal error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()