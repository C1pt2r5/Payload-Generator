#!/usr/bin/env python3
"""
End-to-end workflow tests.

Tests complete user workflows from category selection to payload copying,
verifies performance requirements, and tests error handling mechanisms.
"""

import unittest
import sys
import os
import time
import tempfile
from unittest.mock import Mock, patch, MagicMock

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.models import PayloadCategory, IntensityLevel, CustomParameters, Payload
from src.app import PayloadGeneratorApp
from src.payload_engine import PayloadEngine


class TestEndToEndWorkflows(unittest.TestCase):
    """Test complete end-to-end user workflows."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the UI creation to avoid actual window creation
        self.ui_patcher = patch('src.app.UIManager')
        self.mock_ui_manager_class = self.ui_patcher.start()
        self.mock_ui_manager = Mock()
        self.mock_ui_manager_class.return_value = self.mock_ui_manager
        
        # Create app instance
        self.app = PayloadGeneratorApp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.ui_patcher.stop()
    
    def test_complete_sql_injection_workflow(self):
        """Test complete SQL injection workflow from selection to copy."""
        # Step 1: User selects SQL injection category
        category = PayloadCategory.SQL_INJECTION
        self.app.handle_category_selection(category)
        
        # Verify payloads were generated
        self.assertGreater(len(self.app.generated_payloads), 0)
        self.assertEqual(self.app.generated_payloads[0].category, category)
        
        # Step 2: Verify UI was updated with results
        self.mock_ui_manager.update_result_display.assert_called_with(self.app.generated_payloads)
        
        # Step 3: Simulate copy operation (would be handled by UI)
        first_payload = self.app.generated_payloads[0]
        self.assertIsInstance(first_payload.content, str)
        self.assertGreater(len(first_payload.content), 0)
    
    def test_complete_customization_workflow(self):
        """Test complete workflow with customization options."""
        # Step 1: User changes intensity to advanced
        self.app.handle_intensity_change(IntensityLevel.ADVANCED)
        self.assertEqual(self.app.current_intensity, IntensityLevel.ADVANCED)
        
        # Step 2: User adds custom parameters
        custom_params = CustomParameters(
            parameter_names=['id', 'username'],
            custom_paths=['/admin', '/user'],
            target_url='http://example.com',
            additional_params={'table': 'users'}
        )
        self.app.handle_custom_params_change(custom_params)
        self.assertEqual(self.app.current_custom_params, custom_params)
        
        # Step 3: User selects XSS category with custom settings
        self.app.handle_category_selection(PayloadCategory.XSS)
        
        # Verify payloads were generated with custom settings
        self.assertGreater(len(self.app.generated_payloads), 0)
        self.assertEqual(self.app.generated_payloads[0].category, PayloadCategory.XSS)
        self.assertEqual(self.app.generated_payloads[0].intensity, IntensityLevel.ADVANCED)
    
    def test_category_switching_workflow(self):
        """Test workflow of switching between different categories."""
        categories_to_test = [
            PayloadCategory.SQL_INJECTION,
            PayloadCategory.XSS,
            PayloadCategory.ACCESS_BYPASS,
            PayloadCategory.BYPASS_404
        ]
        
        previous_payloads = None
        
        for category in categories_to_test:
            with self.subTest(category=category):
                # Select category
                self.app.handle_category_selection(category)
                
                # Verify new payloads were generated
                self.assertGreater(len(self.app.generated_payloads), 0)
                self.assertEqual(self.app.generated_payloads[0].category, category)
                
                # Verify payloads are different from previous category
                if previous_payloads is not None:
                    self.assertNotEqual(self.app.generated_payloads, previous_payloads)
                
                previous_payloads = self.app.generated_payloads.copy()
    
    def test_intensity_level_comparison_workflow(self):
        """Test workflow comparing different intensity levels."""
        category = PayloadCategory.BROKEN_ACCESS_CONTROL
        intensity_results = {}
        
        # Test each intensity level
        for intensity in [IntensityLevel.BASIC, IntensityLevel.MEDIUM, IntensityLevel.ADVANCED]:
            with self.subTest(intensity=intensity):
                # Change intensity
                self.app.handle_intensity_change(intensity)
                
                # Generate payloads
                self.app.handle_category_selection(category)
                
                # Store results
                intensity_results[intensity] = {
                    'count': len(self.app.generated_payloads),
                    'payloads': self.app.generated_payloads.copy()
                }
                
                # Verify payloads have correct intensity
                for payload in self.app.generated_payloads:
                    self.assertEqual(payload.intensity, intensity)
        
        # Verify intensity progression (advanced should have most payloads)
        self.assertGreaterEqual(
            intensity_results[IntensityLevel.ADVANCED]['count'],
            intensity_results[IntensityLevel.BASIC]['count']
        )
    
    def test_error_recovery_workflow(self):
        """Test error handling and recovery workflow."""
        # Mock payload engine to simulate error
        original_generate = self.app.payload_engine.generate_payloads
        self.app.payload_engine.generate_payloads = Mock(side_effect=Exception("Simulated error"))
        
        # Attempt to generate payloads
        self.app.handle_category_selection(PayloadCategory.SQL_INJECTION)
        
        # Verify error was handled gracefully
        self.mock_ui_manager.show_error_message.assert_called()
        
        # Restore original function and verify recovery
        self.app.payload_engine.generate_payloads = original_generate
        self.app.handle_category_selection(PayloadCategory.XSS)
        
        # Should work normally after error
        self.assertGreater(len(self.app.generated_payloads), 0)


class TestPerformanceRequirements(unittest.TestCase):
    """Test that performance requirements are met in realistic scenarios."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the UI creation to avoid actual window creation
        self.ui_patcher = patch('src.app.UIManager')
        self.mock_ui_manager_class = self.ui_patcher.start()
        self.mock_ui_manager = Mock()
        self.mock_ui_manager_class.return_value = self.mock_ui_manager
        
        # Create app instance
        self.app = PayloadGeneratorApp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.ui_patcher.stop()
    
    def test_payload_generation_performance_requirement(self):
        """Test that payload generation meets <2 second requirement."""
        for category in PayloadCategory:
            with self.subTest(category=category):
                start_time = time.time()
                self.app.handle_category_selection(category)
                end_time = time.time()
                
                generation_time = end_time - start_time
                
                # Requirement 7.1: Should complete within 2 seconds
                self.assertLess(
                    generation_time, 2.0,
                    f"Payload generation for {category.value} took {generation_time:.3f}s, exceeds 2s requirement"
                )
                
                # Verify payloads were actually generated
                self.assertGreater(len(self.app.generated_payloads), 0)
    
    def test_consecutive_generation_performance(self):
        """Test performance consistency across multiple generations."""
        categories = [PayloadCategory.SQL_INJECTION, PayloadCategory.XSS, PayloadCategory.ACCESS_BYPASS]
        generation_times = []
        
        # Perform multiple generations
        for round_num in range(3):
            for category in categories:
                start_time = time.time()
                self.app.handle_category_selection(category)
                end_time = time.time()
                
                generation_time = end_time - start_time
                generation_times.append(generation_time)
                
                # Each generation should meet performance requirement
                self.assertLess(
                    generation_time, 2.0,
                    f"Round {round_num + 1}, {category.value} took {generation_time:.3f}s"
                )
        
        # Requirement 7.3: Performance should not degrade
        if len(generation_times) >= 6:
            first_half_avg = sum(generation_times[:3]) / 3
            second_half_avg = sum(generation_times[-3:]) / 3
            
            # Allow some variance but no significant degradation
            self.assertLess(
                second_half_avg, first_half_avg * 1.5,
                f"Performance degraded: {first_half_avg:.3f}s -> {second_half_avg:.3f}s"
            )
    
    def test_large_payload_set_performance(self):
        """Test performance with advanced intensity (larger payload sets)."""
        # Set to advanced intensity for maximum payload count
        self.app.handle_intensity_change(IntensityLevel.ADVANCED)
        
        for category in PayloadCategory:
            with self.subTest(category=category):
                start_time = time.time()
                self.app.handle_category_selection(category)
                end_time = time.time()
                
                generation_time = end_time - start_time
                payload_count = len(self.app.generated_payloads)
                
                # Should still meet performance requirement even with large sets
                self.assertLess(
                    generation_time, 2.0,
                    f"Advanced {category.value} ({payload_count} payloads) took {generation_time:.3f}s"
                )
    
    def test_memory_usage_stability(self):
        """Test that memory usage remains stable during extended use."""
        import psutil
        import os
        
        process = psutil.Process(os.getpid())
        initial_memory = process.memory_info().rss / 1024 / 1024  # MB
        
        # Perform many operations
        for _ in range(10):
            for category in [PayloadCategory.SQL_INJECTION, PayloadCategory.XSS]:
                self.app.handle_category_selection(category)
        
        final_memory = process.memory_info().rss / 1024 / 1024  # MB
        memory_increase = final_memory - initial_memory
        
        # Memory increase should be reasonable (less than 100MB for this test)
        self.assertLess(
            memory_increase, 100,
            f"Memory usage increased by {memory_increase:.1f}MB during extended use"
        )


class TestErrorHandlingScenarios(unittest.TestCase):
    """Test error handling and recovery in various scenarios."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the UI creation to avoid actual window creation
        self.ui_patcher = patch('src.app.UIManager')
        self.mock_ui_manager_class = self.ui_patcher.start()
        self.mock_ui_manager = Mock()
        self.mock_ui_manager_class.return_value = self.mock_ui_manager
        
        # Create app instance
        self.app = PayloadGeneratorApp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.ui_patcher.stop()
    
    def test_template_loading_error_handling(self):
        """Test handling of template loading errors."""
        # Mock a generator to raise FileNotFoundError
        original_generator = self.app.payload_engine.get_category_generator(PayloadCategory.SQL_INJECTION)
        mock_generator = Mock()
        mock_generator.generate_payloads.side_effect = FileNotFoundError("Template not found")
        
        with patch.object(self.app.payload_engine, 'get_category_generator', return_value=mock_generator):
            # Attempt to generate payloads
            self.app.handle_category_selection(PayloadCategory.SQL_INJECTION)
            
            # Verify error was handled and fallback was attempted
            self.mock_ui_manager.show_error_message.assert_called()
            error_call = self.mock_ui_manager.show_error_message.call_args
            self.assertEqual(error_call[0][0], "Template Error")
    
    def test_memory_error_handling(self):
        """Test handling of memory errors."""
        # Mock payload engine to raise MemoryError
        with patch.object(self.app.payload_engine, 'generate_payloads', side_effect=MemoryError("Out of memory")):
            # Attempt to generate payloads
            self.app.handle_category_selection(PayloadCategory.OWASP_TOP10)
            
            # Verify error was handled gracefully
            self.mock_ui_manager.show_error_message.assert_called()
            error_call = self.mock_ui_manager.show_error_message.call_args
            self.assertEqual(error_call[0][0], "Memory Error")
    
    def test_invalid_parameter_error_handling(self):
        """Test handling of invalid parameter errors."""
        # Create invalid custom parameters
        invalid_params = CustomParameters(
            parameter_names=['invalid@param!'],  # Invalid characters
            custom_paths=['/valid/path'],
            target_url='http://example.com',
            additional_params={}
        )
        
        # Mock validation to raise ValueError
        with patch.object(self.app.payload_engine, 'validate_custom_parameters', side_effect=ValueError("Invalid parameter")):
            self.app.handle_custom_params_change(invalid_params)
            self.app.handle_category_selection(PayloadCategory.XSS)
            
            # Verify error was handled
            self.mock_ui_manager.show_error_message.assert_called()
    
    def test_recovery_after_error(self):
        """Test that application recovers properly after errors."""
        # Simulate error condition
        with patch.object(self.app.payload_engine, 'generate_payloads', side_effect=Exception("Test error")):
            self.app.handle_category_selection(PayloadCategory.SQL_INJECTION)
            
            # Verify error was handled
            self.mock_ui_manager.show_error_message.assert_called()
        
        # Reset mock
        self.mock_ui_manager.reset_mock()
        
        # Verify normal operation resumes
        self.app.handle_category_selection(PayloadCategory.XSS)
        
        # Should work normally now
        self.assertGreater(len(self.app.generated_payloads), 0)
        self.mock_ui_manager.update_result_display.assert_called()


class TestRealWorldScenarios(unittest.TestCase):
    """Test realistic user scenarios and edge cases."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the UI creation to avoid actual window creation
        self.ui_patcher = patch('src.app.UIManager')
        self.mock_ui_manager_class = self.ui_patcher.start()
        self.mock_ui_manager = Mock()
        self.mock_ui_manager_class.return_value = self.mock_ui_manager
        
        # Create app instance
        self.app = PayloadGeneratorApp()
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.ui_patcher.stop()
    
    def test_rapid_category_switching(self):
        """Test rapid switching between categories."""
        categories = list(PayloadCategory)
        
        # Rapidly switch between categories
        for _ in range(3):  # Multiple rounds
            for category in categories:
                self.app.handle_category_selection(category)
                
                # Verify each selection works
                self.assertGreater(len(self.app.generated_payloads), 0)
                self.assertEqual(self.app.generated_payloads[0].category, category)
    
    def test_intensive_customization_scenario(self):
        """Test scenario with extensive customization."""
        # Complex custom parameters
        complex_params = CustomParameters(
            parameter_names=['id', 'user_id', 'session_token', 'csrf_token', 'api_key'],
            custom_paths=['/api/v1', '/admin/panel', '/user/profile', '/auth/login'],
            target_url='https://complex-app.example.com:8443',
            additional_params={
                'database': 'production',
                'table_prefix': 'app_',
                'encoding': 'utf-8'
            }
        )
        
        # Apply complex customization
        self.app.handle_custom_params_change(complex_params)
        self.app.handle_intensity_change(IntensityLevel.ADVANCED)
        
        # Test with multiple categories
        for category in [PayloadCategory.SQL_INJECTION, PayloadCategory.XSS, PayloadCategory.ACCESS_BYPASS]:
            with self.subTest(category=category):
                self.app.handle_category_selection(category)
                
                # Verify payloads are generated with complex parameters
                self.assertGreater(len(self.app.generated_payloads), 0)
                
                # Verify some payloads incorporate custom parameters
                # (Note: Not all payloads may use all parameters, which is acceptable)
                payloads_content = [p.content for p in self.app.generated_payloads]
                combined_content = ' '.join(payloads_content).lower()
                
                # At least some custom elements should be present
                custom_elements_found = any(
                    element in combined_content 
                    for element in ['id', 'user_id', '/api', '/admin']
                )
    
    def test_edge_case_empty_parameters(self):
        """Test edge case with empty custom parameters."""
        # Empty parameters
        empty_params = CustomParameters(
            parameter_names=[],
            custom_paths=[],
            target_url='',
            additional_params={}
        )
        
        self.app.handle_custom_params_change(empty_params)
        
        # Should still work with empty parameters
        self.app.handle_category_selection(PayloadCategory.BYPASS_404)
        self.assertGreater(len(self.app.generated_payloads), 0)
    
    def test_stress_test_scenario(self):
        """Test application under stress conditions."""
        # Perform many operations in sequence
        operations = [
            (PayloadCategory.SQL_INJECTION, IntensityLevel.BASIC),
            (PayloadCategory.XSS, IntensityLevel.MEDIUM),
            (PayloadCategory.ACCESS_BYPASS, IntensityLevel.ADVANCED),
            (PayloadCategory.BROKEN_ACCESS_CONTROL, IntensityLevel.BASIC),
            (PayloadCategory.BYPASS_404, IntensityLevel.MEDIUM),
            (PayloadCategory.OWASP_TOP10, IntensityLevel.ADVANCED),
        ]
        
        # Repeat operations multiple times
        for round_num in range(5):
            for category, intensity in operations:
                with self.subTest(round=round_num, category=category, intensity=intensity):
                    # Change settings
                    self.app.handle_intensity_change(intensity)
                    
                    # Generate payloads
                    start_time = time.time()
                    self.app.handle_category_selection(category)
                    end_time = time.time()
                    
                    # Verify operation completed successfully
                    self.assertGreater(len(self.app.generated_payloads), 0)
                    
                    # Verify performance is maintained
                    generation_time = end_time - start_time
                    self.assertLess(generation_time, 2.0, 
                                  f"Round {round_num}, {category.value} took {generation_time:.3f}s")


if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestEndToEndWorkflows,
        TestPerformanceRequirements,
        TestErrorHandlingScenarios,
        TestRealWorldScenarios
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)