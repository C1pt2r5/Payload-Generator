#!/usr/bin/env python3
"""
Integration tests for UI components.

Tests button interactions, payload generation workflows, category switching,
and customization panel integration.
"""

import unittest
import sys
import os
import tkinter as tk
from unittest.mock import Mock, patch, MagicMock

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.models import PayloadCategory, IntensityLevel, CustomParameters, Payload
from src.ui.ui_manager import UIManager
from src.app import PayloadGeneratorApp


class TestUIIntegration(unittest.TestCase):
    """Test UI component integration."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Create a test root window
        self.root = tk.Tk()
        self.root.withdraw()  # Hide the window during testing
        
        # Create mock app controller
        self.mock_app = Mock()
        self.mock_app.get_current_intensity.return_value = IntensityLevel.MEDIUM
        self.mock_app.get_current_custom_params.return_value = CustomParameters.create_default()
        self.mock_app.get_available_categories.return_value = list(PayloadCategory)
        
        # Create UI manager
        self.ui_manager = UIManager(self.root, self.mock_app)
    
    def tearDown(self):
        """Clean up test fixtures."""
        if self.root:
            self.root.destroy()
    
    def test_ui_manager_initialization(self):
        """Test UI manager initialization."""
        self.assertIsNotNone(self.ui_manager.root)
        self.assertIsNotNone(self.ui_manager.app_controller)
        self.assertEqual(self.ui_manager.intensity_var.get(), IntensityLevel.MEDIUM.value)
    
    def test_main_interface_creation(self):
        """Test main interface creation."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Verify main components exist
        self.assertIsNotNone(self.ui_manager.main_frame)
        self.assertIsNotNone(self.ui_manager.category_frame)
        self.assertIsNotNone(self.ui_manager.customization_frame)
        self.assertIsNotNone(self.ui_manager.results_frame)
        
        # Verify category buttons exist
        self.assertEqual(len(self.ui_manager.category_buttons), 6)
        for category in PayloadCategory:
            self.assertIn(category, self.ui_manager.category_buttons)
    
    def test_category_button_interaction(self):
        """Test category button interactions."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Test category selection
        test_category = PayloadCategory.SQL_INJECTION
        self.ui_manager._on_category_selected(test_category)
        
        # Verify app controller was called
        self.mock_app.handle_category_selection.assert_called_with(test_category)
    
    def test_intensity_change_handling(self):
        """Test intensity level change handling."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Change intensity
        self.ui_manager.intensity_var.set(IntensityLevel.ADVANCED.value)
        self.ui_manager._on_intensity_changed()
        
        # Verify app controller was called
        self.mock_app.handle_intensity_change.assert_called_with(IntensityLevel.ADVANCED)
    
    def test_custom_parameters_handling(self):
        """Test custom parameters change handling."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Set custom parameters
        self.ui_manager.custom_params_entry.insert(0, "id,user,search")
        self.ui_manager.custom_paths_entry.insert(0, "/admin,/api")
        
        # Trigger parameter change
        self.ui_manager._on_custom_params_changed()
        
        # Verify app controller was called with custom parameters
        self.mock_app.handle_custom_params_change.assert_called()
        
        # Get the actual call arguments
        call_args = self.mock_app.handle_custom_params_change.call_args[0][0]
        self.assertIn('id', call_args.parameter_names)
        self.assertIn('user', call_args.parameter_names)
        self.assertIn('search', call_args.parameter_names)
        self.assertIn('/admin', call_args.custom_paths)
        self.assertIn('/api', call_args.custom_paths)
    
    def test_result_display_update(self):
        """Test result display updates."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Create test payloads
        test_payloads = [
            Payload(
                content="' OR 1=1 --",
                category=PayloadCategory.SQL_INJECTION,
                intensity=IntensityLevel.BASIC,
                description="Basic SQL injection",
                tags=["sql", "basic"]
            ),
            Payload(
                content="<script>alert('xss')</script>",
                category=PayloadCategory.XSS,
                intensity=IntensityLevel.BASIC,
                description="Basic XSS",
                tags=["xss", "basic"]
            )
        ]
        
        # Update result display
        self.ui_manager.update_result_display(test_payloads)
        
        # Verify results are displayed (text widget should have content)
        content = self.ui_manager.results_text.get(1.0, tk.END).strip()
        self.assertGreater(len(content), 0)
        self.assertIn("Basic SQL injection", content)
        self.assertIn("Basic XSS", content)
    
    def test_category_switching_clears_results(self):
        """Test that switching categories clears previous results."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Add some initial content
        test_payloads = [
            Payload(
                content="test payload",
                category=PayloadCategory.SQL_INJECTION,
                intensity=IntensityLevel.BASIC,
                description="Test payload",
                tags=["test"]
            )
        ]
        self.ui_manager.update_result_display(test_payloads)
        
        # Verify content exists
        initial_content = self.ui_manager.results_text.get(1.0, tk.END).strip()
        self.assertGreater(len(initial_content), 0)
        
        # Clear results (simulating category switch)
        self.ui_manager.update_result_display([])
        
        # Verify content is cleared
        cleared_content = self.ui_manager.results_text.get(1.0, tk.END).strip()
        self.assertEqual(cleared_content, "No payloads generated.")
    
    def test_input_validation(self):
        """Test input validation functionality."""
        # Create main interface
        self.ui_manager.create_main_interface()
        
        # Test valid parameter names
        valid_params = self.ui_manager._validate_parameter_names("id,user,search")
        self.assertEqual(valid_params, ['id', 'user', 'search'])
        
        # Test invalid parameter names
        with self.assertRaises(ValueError):
            self.ui_manager._validate_parameter_names("invalid@param")
        
        # Test parameter name length validation
        with self.assertRaises(ValueError):
            long_param = "a" * 51  # Exceeds 50 character limit
            self.ui_manager._validate_parameter_names(long_param)
        
        # Test valid custom paths
        valid_paths = self.ui_manager._validate_custom_paths("/admin,/api")
        self.assertEqual(len(valid_paths), 2)
        
        # Test path sanitization
        sanitized_paths = self.ui_manager._validate_custom_paths("/admin<script>,/api")
        self.assertNotIn('<script>', sanitized_paths[0])


class TestAppIntegration(unittest.TestCase):
    """Test full application integration."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the UI creation to avoid actual window creation
        self.patcher = patch('src.app.UIManager')
        self.mock_ui_manager_class = self.patcher.start()
        self.mock_ui_manager = Mock()
        self.mock_ui_manager_class.return_value = self.mock_ui_manager
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.patcher.stop()
    
    def test_app_initialization(self):
        """Test application initialization."""
        app = PayloadGeneratorApp()
        
        # Verify components are initialized
        self.assertIsNotNone(app.payload_engine)
        self.assertIsNotNone(app.ui_manager)
        self.assertEqual(app.current_intensity, IntensityLevel.MEDIUM)
        self.assertIsNotNone(app.current_custom_params)
    
    def test_category_selection_workflow(self):
        """Test complete category selection workflow."""
        app = PayloadGeneratorApp()
        
        # Test category selection
        test_category = PayloadCategory.XSS
        app.handle_category_selection(test_category)
        
        # Verify payloads were generated
        self.assertGreater(len(app.generated_payloads), 0)
        
        # Verify UI was updated
        self.mock_ui_manager.update_result_display.assert_called_with(app.generated_payloads)
    
    def test_intensity_change_workflow(self):
        """Test intensity change workflow."""
        app = PayloadGeneratorApp()
        
        # Change intensity
        app.handle_intensity_change(IntensityLevel.ADVANCED)
        
        # Verify intensity was updated
        self.assertEqual(app.current_intensity, IntensityLevel.ADVANCED)
    
    def test_custom_parameters_workflow(self):
        """Test custom parameters workflow."""
        app = PayloadGeneratorApp()
        
        # Create custom parameters
        custom_params = CustomParameters(
            parameter_names=['test_param'],
            custom_paths=['/test'],
            target_url='http://test.com',
            additional_params={}
        )
        
        # Update custom parameters
        app.handle_custom_params_change(custom_params)
        
        # Verify parameters were updated
        self.assertEqual(app.current_custom_params, custom_params)
    
    def test_error_handling_integration(self):
        """Test error handling in integrated workflows."""
        app = PayloadGeneratorApp()
        
        # Mock payload engine to raise an exception
        app.payload_engine.generate_payloads = Mock(side_effect=Exception("Test error"))
        
        # Test that error is handled gracefully
        app.handle_category_selection(PayloadCategory.SQL_INJECTION)
        
        # Verify error message was shown
        self.mock_ui_manager.show_error_message.assert_called()


class TestPerformanceIntegration(unittest.TestCase):
    """Test performance requirements in integrated scenarios."""
    
    def setUp(self):
        """Set up test fixtures."""
        # Mock the UI creation to avoid actual window creation
        self.patcher = patch('src.app.UIManager')
        self.mock_ui_manager_class = self.patcher.start()
        self.mock_ui_manager = Mock()
        self.mock_ui_manager_class.return_value = self.mock_ui_manager
    
    def tearDown(self):
        """Clean up test fixtures."""
        self.patcher.stop()
    
    def test_payload_generation_performance(self):
        """Test that payload generation meets performance requirements."""
        import time
        
        app = PayloadGeneratorApp()
        
        # Test each category for performance
        for category in PayloadCategory:
            with self.subTest(category=category):
                start_time = time.time()
                app.handle_category_selection(category)
                end_time = time.time()
                
                generation_time = end_time - start_time
                
                # Should complete within 2 seconds (requirement 7.1)
                self.assertLess(generation_time, 2.0, 
                              f"Payload generation for {category.value} took {generation_time:.2f}s, exceeds 2s limit")
    
    def test_multiple_generation_performance(self):
        """Test performance with multiple consecutive generations."""
        import time
        
        app = PayloadGeneratorApp()
        
        # Perform multiple generations
        categories = [PayloadCategory.SQL_INJECTION, PayloadCategory.XSS, PayloadCategory.ACCESS_BYPASS]
        
        for i in range(3):  # Test 3 rounds
            for category in categories:
                start_time = time.time()
                app.handle_category_selection(category)
                end_time = time.time()
                
                generation_time = end_time - start_time
                
                # Performance should not degrade (requirement 7.3)
                self.assertLess(generation_time, 2.0, 
                              f"Generation {i+1} for {category.value} took {generation_time:.2f}s")


if __name__ == '__main__':
    # Create test suite
    test_suite = unittest.TestSuite()
    
    # Add test classes
    test_classes = [
        TestUIIntegration,
        TestAppIntegration,
        TestPerformanceIntegration
    ]
    
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        test_suite.addTests(tests)
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(test_suite)
    
    # Exit with appropriate code
    sys.exit(0 if result.wasSuccessful() else 1)