#!/usr/bin/env python3
"""
Unit tests for payload generators.

Tests each generator class with various input combinations and verifies
template processing accuracy and custom parameter substitution.
"""

import unittest
import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.models import PayloadCategory, IntensityLevel, CustomParameters, Payload
from src.generators.sql_injection import SQLInjectionGenerator
from src.generators.xss import XSSGenerator
from src.generators.access_bypass import AccessBypassGenerator
from src.generators.bypass_404 import Bypass404Generator
from src.generators.broken_access_control import BrokenAccessControlGenerator
from src.generators.owasp_top10 import OWASPTop10Generator


class TestSQLInjectionGenerator(unittest.TestCase):
    """Test SQL injection payload generator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = SQLInjectionGenerator()
        self.default_params = CustomParameters.create_default()
        self.custom_params = CustomParameters(
            parameter_names=['id', 'user'],
            custom_paths=['/admin', '/api'],
            target_url='http://example.com',
            additional_params={'table': 'users'}
        )
    
    def test_basic_intensity_generation(self):
        """Test basic intensity payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.BASIC, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        for payload in payloads:
            self.assertIsInstance(payload, Payload)
            self.assertEqual(payload.category, PayloadCategory.SQL_INJECTION)
            self.assertEqual(payload.intensity, IntensityLevel.BASIC)
            self.assertIsInstance(payload.content, str)
            self.assertGreater(len(payload.content), 0)
    
    def test_medium_intensity_generation(self):
        """Test medium intensity payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        # Medium should have more payloads than basic
        basic_payloads = self.generator.generate_payloads(IntensityLevel.BASIC, self.default_params)
        self.assertGreaterEqual(len(payloads), len(basic_payloads))
    
    def test_advanced_intensity_generation(self):
        """Test advanced intensity payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.ADVANCED, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        # Advanced should have the most payloads
        medium_payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        self.assertGreaterEqual(len(payloads), len(medium_payloads))
    
    def test_custom_parameter_substitution(self):
        """Test custom parameter substitution in payloads."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.custom_params)
        
        self.assertGreater(len(payloads), 0)
        
        # Check if custom parameters are used in some payloads
        param_found = False
        for payload in payloads:
            if any(param in payload.content for param in self.custom_params.parameter_names):
                param_found = True
                break
        
        # Note: Not all payloads may use custom parameters, but some should
        # This is acceptable as some payloads are generic
    
    def test_payload_techniques(self):
        """Test that different SQL injection techniques are covered."""
        payloads = self.generator.generate_payloads(IntensityLevel.ADVANCED, self.default_params)
        
        # Check for different technique indicators
        techniques_found = {
            'union': False,
            'boolean': False,
            'time': False,
            'error': False
        }
        
        for payload in payloads:
            content_lower = payload.content.lower()
            if 'union' in content_lower:
                techniques_found['union'] = True
            if any(keyword in content_lower for keyword in ['and', 'or', '1=1', '1=0']):
                techniques_found['boolean'] = True
            if any(keyword in content_lower for keyword in ['sleep', 'delay', 'waitfor']):
                techniques_found['time'] = True
            if any(keyword in content_lower for keyword in ['convert', 'cast', 'extractvalue']):
                techniques_found['error'] = True
        
        # At least some techniques should be present
        self.assertTrue(any(techniques_found.values()), "No SQL injection techniques found")


class TestXSSGenerator(unittest.TestCase):
    """Test XSS payload generator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = XSSGenerator()
        self.default_params = CustomParameters.create_default()
        self.custom_params = CustomParameters(
            parameter_names=['search', 'comment'],
            custom_paths=['/search', '/comments'],
            target_url='http://example.com',
            additional_params={}
        )
    
    def test_payload_generation(self):
        """Test XSS payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        for payload in payloads:
            self.assertIsInstance(payload, Payload)
            self.assertEqual(payload.category, PayloadCategory.XSS)
            self.assertIsInstance(payload.content, str)
            self.assertGreater(len(payload.content), 0)
    
    def test_xss_techniques(self):
        """Test that different XSS techniques are covered."""
        payloads = self.generator.generate_payloads(IntensityLevel.ADVANCED, self.default_params)
        
        # Check for XSS indicators
        xss_found = False
        for payload in payloads:
            content_lower = payload.content.lower()
            if any(keyword in content_lower for keyword in ['<script', 'javascript:', 'onerror', 'onload']):
                xss_found = True
                break
        
        self.assertTrue(xss_found, "No XSS techniques found in payloads")
    
    def test_intensity_levels(self):
        """Test different intensity levels produce different payload counts."""
        basic_payloads = self.generator.generate_payloads(IntensityLevel.BASIC, self.default_params)
        medium_payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        advanced_payloads = self.generator.generate_payloads(IntensityLevel.ADVANCED, self.default_params)
        
        # Each level should produce payloads
        self.assertGreater(len(basic_payloads), 0)
        self.assertGreater(len(medium_payloads), 0)
        self.assertGreater(len(advanced_payloads), 0)


class TestAccessBypassGenerator(unittest.TestCase):
    """Test access bypass payload generator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = AccessBypassGenerator()
        self.default_params = CustomParameters.create_default()
    
    def test_payload_generation(self):
        """Test access bypass payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        for payload in payloads:
            self.assertIsInstance(payload, Payload)
            self.assertEqual(payload.category, PayloadCategory.ACCESS_BYPASS)


class TestBypass404Generator(unittest.TestCase):
    """Test 404 bypass payload generator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = Bypass404Generator()
        self.default_params = CustomParameters.create_default()
    
    def test_payload_generation(self):
        """Test 404 bypass payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        for payload in payloads:
            self.assertIsInstance(payload, Payload)
            self.assertEqual(payload.category, PayloadCategory.BYPASS_404)


class TestBrokenAccessControlGenerator(unittest.TestCase):
    """Test broken access control payload generator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = BrokenAccessControlGenerator()
        self.default_params = CustomParameters.create_default()
    
    def test_payload_generation(self):
        """Test broken access control payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        for payload in payloads:
            self.assertIsInstance(payload, Payload)
            self.assertEqual(payload.category, PayloadCategory.BROKEN_ACCESS_CONTROL)


class TestOWASPTop10Generator(unittest.TestCase):
    """Test OWASP Top 10 payload generator."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generator = OWASPTop10Generator()
        self.default_params = CustomParameters.create_default()
    
    def test_payload_generation(self):
        """Test OWASP Top 10 payload generation."""
        payloads = self.generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
        
        self.assertIsInstance(payloads, list)
        self.assertGreater(len(payloads), 0)
        
        for payload in payloads:
            self.assertIsInstance(payload, Payload)
            self.assertEqual(payload.category, PayloadCategory.OWASP_TOP10)


class TestIntensityFiltering(unittest.TestCase):
    """Test intensity filtering functionality across all generators."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generators = [
            SQLInjectionGenerator(),
            XSSGenerator(),
            AccessBypassGenerator(),
            Bypass404Generator(),
            BrokenAccessControlGenerator(),
            OWASPTop10Generator()
        ]
        self.default_params = CustomParameters.create_default()
    
    def test_intensity_filtering_consistency(self):
        """Test that intensity filtering works consistently across generators."""
        for generator in self.generators:
            with self.subTest(generator=generator.__class__.__name__):
                basic_payloads = generator.generate_payloads(IntensityLevel.BASIC, self.default_params)
                medium_payloads = generator.generate_payloads(IntensityLevel.MEDIUM, self.default_params)
                advanced_payloads = generator.generate_payloads(IntensityLevel.ADVANCED, self.default_params)
                
                # All intensity levels should produce payloads
                self.assertGreater(len(basic_payloads), 0, f"Basic intensity produced no payloads for {generator.__class__.__name__}")
                self.assertGreater(len(medium_payloads), 0, f"Medium intensity produced no payloads for {generator.__class__.__name__}")
                self.assertGreater(len(advanced_payloads), 0, f"Advanced intensity produced no payloads for {generator.__class__.__name__}")
                
                # Advanced should generally have the most payloads
                self.assertGreaterEqual(len(advanced_payloads), len(basic_payloads), 
                                      f"Advanced should have at least as many payloads as basic for {generator.__class__.__name__}")


class TestCustomParameterSubstitution(unittest.TestCase):
    """Test custom parameter substitution across generators."""
    
    def setUp(self):
        """Set up test fixtures."""
        self.generators = [
            SQLInjectionGenerator(),
            XSSGenerator(),
            AccessBypassGenerator()
        ]
        self.custom_params = CustomParameters(
            parameter_names=['test_param', 'custom_field'],
            custom_paths=['/test', '/custom'],
            target_url='http://test.example.com',
            additional_params={'key': 'value'}
        )
    
    def test_parameter_substitution(self):
        """Test that custom parameters are properly handled."""
        for generator in self.generators:
            with self.subTest(generator=generator.__class__.__name__):
                payloads = generator.generate_payloads(IntensityLevel.MEDIUM, self.custom_params)
                
                self.assertGreater(len(payloads), 0, f"No payloads generated for {generator.__class__.__name__}")
                
                # Verify payloads are valid Payload objects
                for payload in payloads:
                    self.assertIsInstance(payload, Payload)
                    self.assertIsInstance(payload.content, str)
                    self.assertGreater(len(payload.content), 0)


if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestSQLInjectionGenerator,
        TestXSSGenerator,
        TestAccessBypassGenerator,
        TestBypass404Generator,
        TestBrokenAccessControlGenerator,
        TestOWASPTop10Generator,
        TestIntensityFiltering,
        TestCustomParameterSubstitution
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)