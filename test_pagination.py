#!/usr/bin/env python3
"""
Test script to verify pagination functionality works correctly.
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.models import PayloadCategory, IntensityLevel, CustomParameters, Payload
from src.ui.ui_manager import UIManager
import tkinter as tk

def test_pagination():
    """Test pagination functionality."""
    print("Testing pagination functionality...")
    
    # Create test payloads
    test_payloads = []
    for i in range(1, 101):  # Create 100 test payloads
        payload = Payload(
            content=f"test_payload_{i}",
            category=PayloadCategory.XSS,
            intensity=IntensityLevel.MEDIUM,
            description=f"Test Payload {i}",
            tags=["test", "pagination"]
        )
        test_payloads.append(payload)
    
    print(f"Created {len(test_payloads)} test payloads")
    
    # Create a minimal UI for testing
    root = tk.Tk()
    root.withdraw()  # Hide the window for testing
    
    # Mock app controller
    class MockAppController:
        def handle_category_selection(self, category):
            pass
        def handle_intensity_change(self, intensity):
            pass
        def handle_custom_params_change(self, params):
            pass
    
    # Create UI manager
    ui_manager = UIManager(root, MockAppController())
    
    # Initialize UI components manually for testing
    ui_manager.main_frame = tk.Frame(root)
    ui_manager.results_frame = tk.Frame(ui_manager.main_frame)
    ui_manager.pagination_frame = tk.Frame(ui_manager.results_frame)
    ui_manager.prev_button = tk.Button(ui_manager.pagination_frame, text="Previous")
    ui_manager.next_button = tk.Button(ui_manager.pagination_frame, text="Next")
    ui_manager.page_label = tk.Label(ui_manager.pagination_frame, text="Page 0 of 0")
    ui_manager.per_page_var = tk.StringVar(value="20")
    ui_manager.results_text = tk.Text(ui_manager.results_frame)
    ui_manager.copy_buttons_frame = tk.Frame(ui_manager.results_frame)
    
    # Initialize pagination state
    ui_manager.all_payloads = []
    ui_manager.current_page = 0
    ui_manager.payloads_per_page = 20
    ui_manager.total_pages = 0
    
    # Test pagination
    ui_manager.update_result_display(test_payloads)
    
    # Verify pagination state
    assert ui_manager.total_pages == 5, f"Expected 5 pages, got {ui_manager.total_pages}"
    assert ui_manager.current_page == 0, f"Expected current page 0, got {ui_manager.current_page}"
    assert ui_manager.payloads_per_page == 20, f"Expected 20 per page, got {ui_manager.payloads_per_page}"
    
    print("✓ Initial pagination state correct")
    
    # Test navigation
    ui_manager._on_next_page()
    assert ui_manager.current_page == 1, f"Expected page 1 after next, got {ui_manager.current_page}"
    
    ui_manager._on_previous_page()
    assert ui_manager.current_page == 0, f"Expected page 0 after previous, got {ui_manager.current_page}"
    
    print("✓ Page navigation works")
    
    # Test per-page change
    ui_manager.per_page_var.set("50")
    ui_manager._on_per_page_changed()
    assert ui_manager.payloads_per_page == 50, f"Expected 50 per page, got {ui_manager.payloads_per_page}"
    assert ui_manager.total_pages == 2, f"Expected 2 pages with 50 per page, got {ui_manager.total_pages}"
    
    print("✓ Per-page change works")
    
    # Test with URL-targeted payloads
    custom_params = CustomParameters(
        parameter_names=[],
        custom_paths=[],
        target_url="https://example.com",
        additional_params={}
    )
    
    url_payloads = []
    for i in range(1, 31):  # Create 30 URL-targeted payloads
        payload = Payload(
            content=f"<script>window.location='https://example.com/test_{i}'</script>",
            category=PayloadCategory.XSS,
            intensity=IntensityLevel.ADVANCED,
            description=f"URL-Targeted XSS Payload {i}",
            tags=["xss", "url_targeted", "advanced"]
        )
        url_payloads.append(payload)
    
    ui_manager.update_result_display(url_payloads)
    
    # Verify URL payloads pagination
    assert ui_manager.total_pages == 1, f"Expected 1 page for 30 payloads with 50 per page, got {ui_manager.total_pages}"
    
    print("✓ URL-targeted payloads pagination works")
    
    root.destroy()
    print("\n🎉 All pagination tests passed!")

if __name__ == "__main__":
    test_pagination()