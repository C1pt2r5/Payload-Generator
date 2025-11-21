#!/usr/bin/env python3
"""
Simple test script to verify the payload generator GUI functionality.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.app import PayloadGeneratorApp
from src.models import PayloadCategory, IntensityLevel

def test_payload_generation():
    """Test payload generation without GUI."""
    print("Testing payload generation...")
    
    try:
        # Create app instance
        app = PayloadGeneratorApp()
        
        # Test SQL injection payload generation
        print("Testing SQL injection payloads...")
        app.handle_category_selection(PayloadCategory.SQL_INJECTION)
        print(f"Generated {len(app.generated_payloads)} SQL injection payloads")
        
        # Test XSS payload generation
        print("Testing XSS payloads...")
        app.handle_category_selection(PayloadCategory.XSS)
        print(f"Generated {len(app.generated_payloads)} XSS payloads")
        
        # Test with different intensity
        print("Testing with basic intensity...")
        app.handle_intensity_change(IntensityLevel.BASIC)
        app.handle_category_selection(PayloadCategory.ACCESS_BYPASS)
        print(f"Generated {len(app.generated_payloads)} access bypass payloads (basic)")
        
        print("All tests passed!")
        return True
        
    except Exception as e:
        print(f"Test failed: {e}")
        return False

if __name__ == "__main__":
    success = test_payload_generation()
    sys.exit(0 if success else 1)