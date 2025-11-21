#!/usr/bin/env python3
"""Quick test of the payload engine"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.payload_engine import PayloadEngine
from src.models import PayloadCategory, IntensityLevel, CustomParameters

def test_engine():
    """Test the payload engine functionality."""
    try:
        # Initialize engine
        engine = PayloadEngine()
        print("✓ Payload engine initialized successfully")
        
        # Test SQL injection generation
        payloads = engine.generate_payloads(
            PayloadCategory.SQL_INJECTION, 
            IntensityLevel.BASIC
        )
        print(f"✓ Generated {len(payloads)} SQL injection payloads")
        
        # Test XSS generation
        payloads = engine.generate_payloads(
            PayloadCategory.XSS, 
            IntensityLevel.MEDIUM
        )
        print(f"✓ Generated {len(payloads)} XSS payloads")
        
        # Test with custom parameters
        custom_params = CustomParameters(
            parameter_names=['id', 'user'],
            custom_paths=['/admin', '/api'],
            target_url='http://example.com',
            additional_params={}
        )
        
        payloads = engine.generate_payloads(
            PayloadCategory.ACCESS_BYPASS,
            IntensityLevel.ADVANCED,
            custom_params
        )
        print(f"✓ Generated {len(payloads)} access bypass payloads with custom parameters")
        
        # Show statistics
        stats = engine.get_generation_statistics()
        print(f"✓ Total generations: {stats['total_generations']}")
        print(f"✓ Total payloads: {stats['total_payloads']}")
        
        print("\n🎉 All tests passed! Payload engine is working correctly.")
        
    except Exception as e:
        print(f"❌ Test failed: {e}")
        return False
    
    return True

if __name__ == "__main__":
    test_engine()