"""
Main Application Controller

Orchestrates the entire payload generator application and manages the main window.
"""

import tkinter as tk
from tkinter import ttk
import logging
import sys
import os

from .payload_engine import PayloadEngine
from .ui.ui_manager import UIManager
from .models import PayloadCategory, IntensityLevel, CustomParameters

# Import logging configuration
from .logging_config import setup_logging, log_application_start, log_application_end, PayloadGeneratorLogger

# Configure logging
setup_logging()

class PayloadGeneratorApp:
    """Main application controller for the Payload Generator Tool."""
    
    def __init__(self):
        """Initialize the application and create main window."""
        self.logger = PayloadGeneratorLogger(__name__)
        log_application_start()
        self.logger.logger.info("Initializing Payload Generator Application")
        
        # Create main window
        self.root = tk.Tk()
        self.root.title("Payload Generator Tool")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        # Set minimum window size
        self.root.minsize(800, 600)
        
        # Configure window styling
        self._configure_window_style()
        
        # Initialize payload engine
        try:
            self.payload_engine = PayloadEngine()
            self.logger.logger.info("Payload engine initialized")
        except Exception as e:
            self.logger.logger.error(f"Failed to initialize payload engine: {e}")
            raise
        
        # Initialize UI manager
        try:
            self.ui_manager = UIManager(self.root, self)
            self.logger.logger.info("UI manager initialized")
        except Exception as e:
            self.logger.logger.error(f"Failed to initialize UI manager: {e}")
            raise
        
        # Current state
        self.current_intensity = IntensityLevel.MEDIUM
        self.current_custom_params = CustomParameters.create_default()
        self.generated_payloads = []
        
        self.logger.logger.info("Application initialized successfully")
    
    def _configure_window_style(self):
        """Configure window styling and theme."""
        try:
            # Configure window icon (if available)
            pass  # Icon will be added later
            
            # Set window properties
            self.root.configure(bg='#f0f0f0')
            
            # Configure grid weights for responsive design
            self.root.columnconfigure(0, weight=1)
            self.root.rowconfigure(0, weight=1)
            
        except Exception as e:
            self.logger.logger.debug(f"Could not configure window style: {e}")
    
    def create_main_interface(self):
        """Set up the primary UI layout."""
        self.logger.logger.info("Creating main interface")
        
        try:
            # Create the main interface using UI manager
            self.ui_manager.create_main_interface()
            self.logger.logger.info("Main interface created successfully")
            
        except Exception as e:
            self.logger.logger.error(f"Failed to create main interface: {e}")
            raise
    
    def handle_category_selection(self, category: PayloadCategory):
        """Process payload category selection."""
        self.logger.logger.info(f"Category selected: {category.value}")
        
        try:
            # Generate payloads for the selected category
            self.generated_payloads = self.payload_engine.generate_payloads(
                category=category,
                intensity=self.current_intensity,
                custom_params=self.current_custom_params
            )
            
            # Update UI with generated payloads
            self.ui_manager.update_result_display(self.generated_payloads)
            
            self.logger.logger.info(f"Generated {len(self.generated_payloads)} payloads for {category.value}")
            
        except FileNotFoundError as e:
            error_msg = f"Template files missing for {category.value}. Please check installation."
            self.logger.logger.error(f"Template file error: {e}")
            self.ui_manager.show_error_message("Template Error", error_msg)
            # Graceful degradation - show basic payloads if available
            self._show_fallback_payloads(category)
            
        except ValueError as e:
            error_msg = f"Invalid parameters for {category.value}: {str(e)}"
            self.logger.logger.error(error_msg)
            self.ui_manager.show_error_message("Parameter Error", error_msg)
            
        except MemoryError as e:
            error_msg = f"Insufficient memory to generate payloads for {category.value}"
            self.logger.logger.error(f"Memory error: {e}")
            self.ui_manager.show_error_message("Memory Error", error_msg)
            
        except Exception as e:
            error_msg = f"Unexpected error generating payloads for {category.value}: {str(e)}"
            self.logger.logger.error(error_msg, exc_info=True)
            self.ui_manager.show_error_message("Payload Generation Error", error_msg)
    
    def _show_fallback_payloads(self, category: PayloadCategory):
        """Show basic fallback payloads when templates are missing."""
        try:
            from .models import Payload
            
            # Create basic fallback payloads
            fallback_payloads = [
                Payload(
                    content="Basic payload for testing",
                    category=category,
                    intensity=IntensityLevel.BASIC,
                    description="Fallback payload",
                    tags=["fallback"]
                )
            ]
            
            self.ui_manager.update_result_display(fallback_payloads)
            self.ui_manager.show_info_message(
                "Fallback Mode", 
                f"Using basic fallback payloads for {category.value}"
            )
            
        except Exception as e:
            self.logger.logger.error(f"Failed to show fallback payloads: {e}")
    
    def handle_intensity_change(self, intensity: IntensityLevel):
        """Handle intensity level change."""
        self.logger.logger.info(f"Intensity changed to: {intensity.value}")
        self.current_intensity = intensity
    
    def handle_custom_params_change(self, custom_params: CustomParameters):
        """Handle custom parameters change."""
        self.logger.logger.info("Custom parameters updated")
        self.current_custom_params = custom_params
    
    def get_current_intensity(self) -> IntensityLevel:
        """Get current intensity level."""
        return self.current_intensity
    
    def get_current_custom_params(self) -> CustomParameters:
        """Get current custom parameters."""
        return self.current_custom_params
    
    def get_available_categories(self):
        """Get available payload categories."""
        return self.payload_engine.get_available_categories()
    
    def run(self):
        """Start the application main loop."""
        self.logger.logger.info("Starting application")
        
        # Create the main interface
        self.create_main_interface()
        
        # Start the Tkinter main loop
        try:
            self.root.mainloop()
        except Exception as e:
            self.logger.logger.error(f"Application error: {e}")
            raise
        finally:
            log_application_end()