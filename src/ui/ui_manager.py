"""
UI Manager

Manages all user interface components and interactions for the payload generator.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
import logging
from typing import List, Optional

from ..models import PayloadCategory, IntensityLevel, CustomParameters, Payload


class UIManager:
    """Manages all user interface components and interactions."""
    
    def __init__(self, root: tk.Tk, app_controller):
        """Initialize UI manager with root window and app controller."""
        self.root = root
        self.app_controller = app_controller
        self.logger = logging.getLogger(__name__)
        
        # UI components
        self.main_frame = None
        self.category_frame = None
        self.customization_frame = None
        self.results_frame = None
        
        # Category buttons
        self.category_buttons = {}
        
        # Customization widgets
        self.intensity_var = tk.StringVar(value=IntensityLevel.MEDIUM.value)
        self.custom_params_entry = None
        self.custom_paths_entry = None
        self.target_url_entry = None
        
        # Results widgets
        self.results_text = None
        self.copy_buttons_frame = None
        self.pagination_frame = None
        self.prev_button = None
        self.next_button = None
        self.page_label = None
        
        # Pagination state
        self.all_payloads = []
        self.current_page = 0
        self.payloads_per_page = 20
        self.total_pages = 0
        
        self.logger.info("UI Manager initialized")
    
    def create_main_interface(self):
        """Create the main interface layout."""
        self.logger.info("Creating main interface layout")
        
        # Create main container frame
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid weights
        self.main_frame.columnconfigure(0, weight=1)
        self.main_frame.rowconfigure(3, weight=1)  # Results area gets most space
        
        # Create interface sections with progressive loading
        self.root.after_idle(self._create_url_input_section)
        self.root.after_idle(self._create_category_buttons)
        self.root.after_idle(self._create_customization_panel)
        self.root.after_idle(self._create_results_area)
        
        # Apply performance optimizations
        self.root.after_idle(self._optimize_widget_performance)
        
        # Add keyboard shortcuts for pagination
        self._add_page_navigation_shortcuts()
        
        self.logger.info("Main interface created successfully")
    
    def _create_url_input_section(self):
        """Create URL input section at the top of the interface."""
        self.logger.info("Creating URL input section")
        
        # URL input frame
        url_frame = ttk.LabelFrame(self.main_frame, text="Target Website URL", padding="10")
        url_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Configure grid
        url_frame.columnconfigure(1, weight=1)
        
        # URL label
        url_label = ttk.Label(url_frame, text="Target URL:")
        url_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        # URL entry field
        self.target_url_entry = ttk.Entry(url_frame, width=60, font=('Consolas', 10))
        self.target_url_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(0, 10))
        self.target_url_entry.bind('<KeyRelease>', self._on_url_changed)
        
        # Set placeholder text
        self.target_url_entry.insert(0, "https://example.com")
        self.target_url_entry.bind('<FocusIn>', self._on_url_focus_in)
        self.target_url_entry.bind('<FocusOut>', self._on_url_focus_out)
        
        # URL validation indicator
        self.url_status_label = ttk.Label(url_frame, text="✓ Valid URL", foreground="green")
        self.url_status_label.grid(row=0, column=2, sticky=tk.W, padx=(10, 0))
        
        # Help text
        help_text = ttk.Label(
            url_frame, 
            text="Enter the target website URL. Generated payloads will be tailored for this URL.",
            font=('Arial', 8),
            foreground="gray"
        )
        help_text.grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=(5, 0))
        
        self.logger.info("URL input section created")
    
    def _create_category_buttons(self):
        """Create category selection buttons."""
        self.logger.info("Creating category buttons")
        
        # Category selection frame
        self.category_frame = ttk.LabelFrame(self.main_frame, text="Payload Categories", padding="10")
        self.category_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Configure grid for 3x2 layout
        for i in range(3):
            self.category_frame.columnconfigure(i, weight=1)
        
        # Category button definitions
        categories = [
            (PayloadCategory.SQL_INJECTION, "SQL Injection", 0, 0),
            (PayloadCategory.XSS, "XSS", 0, 1),
            (PayloadCategory.BYPASS_404, "404 Bypass", 0, 2),
            (PayloadCategory.ACCESS_BYPASS, "Access Bypass", 1, 0),
            (PayloadCategory.BROKEN_ACCESS_CONTROL, "Broken Access", 1, 1),
            (PayloadCategory.OWASP_TOP10, "OWASP Top 10", 1, 2)
        ]
        
        # Create buttons
        for category, text, row, col in categories:
            btn = ttk.Button(
                self.category_frame,
                text=text,
                width=15,
                command=lambda cat=category: self._on_category_selected(cat)
            )
            btn.grid(row=row, column=col, padx=5, pady=5, sticky=(tk.W, tk.E))
            self.category_buttons[category] = btn
        
        self.logger.info("Category buttons created")
    
    def _create_customization_panel(self):
        """Create customization panel with intensity and custom inputs."""
        self.logger.info("Creating customization panel")
        
        # Customization frame
        self.customization_frame = ttk.LabelFrame(self.main_frame, text="Customization", padding="10")
        self.customization_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Configure grid
        self.customization_frame.columnconfigure(1, weight=1)
        
        # Intensity selection
        intensity_label = ttk.Label(self.customization_frame, text="Intensity:")
        intensity_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        intensity_frame = ttk.Frame(self.customization_frame)
        intensity_frame.grid(row=0, column=1, sticky=(tk.W, tk.E))
        
        # Intensity radio buttons
        for i, intensity in enumerate([IntensityLevel.BASIC, IntensityLevel.MEDIUM, IntensityLevel.ADVANCED]):
            rb = ttk.Radiobutton(
                intensity_frame,
                text=intensity.value.title(),
                variable=self.intensity_var,
                value=intensity.value,
                command=self._on_intensity_changed
            )
            rb.grid(row=0, column=i, padx=(0, 15), sticky=tk.W)
        
        # Custom parameters
        params_label = ttk.Label(self.customization_frame, text="Custom Params:")
        params_label.grid(row=1, column=0, sticky=tk.W, padx=(0, 10), pady=(10, 0))
        
        self.custom_params_entry = ttk.Entry(self.customization_frame, width=50)
        self.custom_params_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=(10, 0))
        self.custom_params_entry.bind('<KeyRelease>', self._on_custom_params_changed)
        
        # Custom paths
        paths_label = ttk.Label(self.customization_frame, text="Custom Paths:")
        paths_label.grid(row=2, column=0, sticky=tk.W, padx=(0, 10), pady=(5, 0))
        
        self.custom_paths_entry = ttk.Entry(self.customization_frame, width=50)
        self.custom_paths_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), pady=(5, 0))
        self.custom_paths_entry.bind('<KeyRelease>', self._on_custom_params_changed)
        
        self.logger.info("Customization panel created")
    
    def _create_results_area(self):
        """Create results display area."""
        self.logger.info("Creating results area")
        
        # Results frame
        self.results_frame = ttk.LabelFrame(self.main_frame, text="Generated Payloads", padding="10")
        self.results_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure grid
        self.results_frame.columnconfigure(0, weight=1)
        self.results_frame.rowconfigure(0, weight=1)
        
        # Results text area with scrollbar
        self.results_text = scrolledtext.ScrolledText(
            self.results_frame,
            wrap=tk.WORD,
            width=80,
            height=18,
            font=('Consolas', 10)
        )
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Pagination controls frame
        self.pagination_frame = ttk.Frame(self.results_frame)
        self.pagination_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Configure pagination frame grid
        self.pagination_frame.columnconfigure(1, weight=1)
        
        # Previous button
        self.prev_button = ttk.Button(
            self.pagination_frame,
            text="◀ Previous",
            command=self._on_previous_page,
            state='disabled'
        )
        self.prev_button.grid(row=0, column=0, padx=(0, 10))
        
        # Page info label
        self.page_label = ttk.Label(
            self.pagination_frame,
            text="Page 0 of 0 (0 payloads)",
            font=('Arial', 10)
        )
        self.page_label.grid(row=0, column=1)
        
        # Next button
        self.next_button = ttk.Button(
            self.pagination_frame,
            text="Next ▶",
            command=self._on_next_page,
            state='disabled'
        )
        self.next_button.grid(row=0, column=2, padx=(10, 0))
        
        # Payloads per page selector
        per_page_frame = ttk.Frame(self.pagination_frame)
        per_page_frame.grid(row=0, column=3, padx=(20, 0))
        
        ttk.Label(per_page_frame, text="Per page:").grid(row=0, column=0, padx=(0, 5))
        
        self.per_page_var = tk.StringVar(value="20")
        per_page_combo = ttk.Combobox(
            per_page_frame,
            textvariable=self.per_page_var,
            values=["10", "20", "50", "100"],
            width=5,
            state="readonly"
        )
        per_page_combo.grid(row=0, column=1)
        per_page_combo.bind('<<ComboboxSelected>>', self._on_per_page_changed)
        
        # Copy buttons frame
        self.copy_buttons_frame = ttk.Frame(self.results_frame)
        self.copy_buttons_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(10, 0))
        
        self.logger.info("Results area created")
    
    def _on_category_selected(self, category: PayloadCategory):
        """Handle category button click."""
        self.logger.info(f"Category button clicked: {category.value}")
        
        # Validate intensity selection before proceeding
        if not self._validate_intensity_selection():
            return
        
        # Provide immediate visual feedback
        self._show_processing_feedback(category)
        
        # Highlight selected category
        self._highlight_selected_category(category)
        
        # Delegate to app controller with slight delay to show feedback
        self.root.after(50, lambda: self.app_controller.handle_category_selection(category))
    
    def _show_processing_feedback(self, category: PayloadCategory):
        """Show processing feedback to user."""
        if category in self.category_buttons:
            button = self.category_buttons[category]
            original_text = button.cget('text')
            
            # Change button text to show processing
            button.config(text="Generating...")
            button.config(state='disabled')
            
            # Restore button after a short delay
            self.root.after(2000, lambda: self._restore_button(button, original_text))
    
    def _restore_button(self, button: ttk.Button, original_text: str):
        """Restore button to original state."""
        button.config(text=original_text)
        button.config(state='normal')
    
    def _on_intensity_changed(self):
        """Handle intensity level change."""
        intensity_value = self.intensity_var.get()
        intensity = IntensityLevel(intensity_value)
        self.logger.info(f"Intensity changed to: {intensity.value}")
        
        # Delegate to app controller
        self.app_controller.handle_intensity_change(intensity)
    
    def _on_custom_params_changed(self, event=None):
        """Handle custom parameters change."""
        params_text = self.custom_params_entry.get().strip()
        paths_text = self.custom_paths_entry.get().strip()
        target_url = self.target_url_entry.get().strip() if self.target_url_entry else ""
        
        # Validate and parse parameters
        try:
            param_names = self._validate_parameter_names(params_text)
            custom_paths = self._validate_custom_paths(paths_text)
            validated_url = self._validate_target_url(target_url)
            
            # Create custom parameters object
            custom_params = CustomParameters(
                parameter_names=param_names,
                custom_paths=custom_paths,
                target_url=validated_url,
                additional_params={}
            )
            
            # Delegate to app controller
            self.app_controller.handle_custom_params_change(custom_params)
            
        except ValueError as e:
            self.logger.warning(f"Invalid input: {e}")
            # Could show validation error to user if needed
    
    def _on_url_changed(self, event=None):
        """Handle target URL change."""
        url_text = self.target_url_entry.get().strip()
        
        try:
            # Validate URL
            validated_url = self._validate_target_url(url_text)
            
            # Update status indicator
            self.url_status_label.config(text="✓ Valid URL", foreground="green")
            
            # Update custom parameters
            self._on_custom_params_changed()
            
        except ValueError as e:
            # Show invalid URL status
            self.url_status_label.config(text="⚠ Invalid URL", foreground="red")
            self.logger.warning(f"Invalid URL: {e}")
    
    def _on_url_focus_in(self, event):
        """Handle URL entry focus in (clear placeholder)."""
        if self.target_url_entry.get() == "https://example.com":
            self.target_url_entry.delete(0, tk.END)
    
    def _on_url_focus_out(self, event):
        """Handle URL entry focus out (restore placeholder if empty)."""
        if not self.target_url_entry.get().strip():
            self.target_url_entry.insert(0, "https://example.com")
    
    def _validate_parameter_names(self, params_text: str) -> List[str]:
        """Validate parameter names for proper format and length."""
        if not params_text:
            return []
        
        param_names = []
        for param in params_text.split(','):
            param = param.strip()
            if not param:
                continue
                
            # Validate parameter name format (alphanumeric, underscore, hyphen)
            if not param.replace('_', '').replace('-', '').isalnum():
                raise ValueError(f"Invalid parameter name format: {param}")
            
            # Validate parameter name length (max 50 characters)
            if len(param) > 50:
                raise ValueError(f"Parameter name too long (max 50 chars): {param}")
            
            param_names.append(param)
        
        return param_names
    
    def _validate_custom_paths(self, paths_text: str) -> List[str]:
        """Validate custom paths to prevent injection attacks."""
        if not paths_text:
            return []
        
        custom_paths = []
        for path in paths_text.split(','):
            path = path.strip()
            if not path:
                continue
            
            # Sanitize path input to prevent injection
            sanitized_path = self._sanitize_path_input(path)
            
            # Validate path length (max 200 characters)
            if len(sanitized_path) > 200:
                raise ValueError(f"Path too long (max 200 chars): {path}")
            
            custom_paths.append(sanitized_path)
        
        return custom_paths
    
    def _sanitize_path_input(self, path: str) -> str:
        """Sanitize path input to prevent injection attacks."""
        # Remove potentially dangerous characters
        dangerous_chars = ['<', '>', '"', "'", '&', '|', ';', '`', '$']
        sanitized = path
        
        for char in dangerous_chars:
            sanitized = sanitized.replace(char, '')
        
        # Limit consecutive dots and slashes
        while '..' in sanitized:
            sanitized = sanitized.replace('..', '.')
        while '//' in sanitized:
            sanitized = sanitized.replace('//', '/')
        
        return sanitized.strip()
    
    def _validate_target_url(self, url: str) -> str:
        """Validate target URL format and security."""
        if not url:
            return ""
        
        # Basic URL format validation
        import re
        
        # Allow common URL schemes
        url_pattern = r'^https?://[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9\-]{0,61}[a-zA-Z0-9])?)*(/.*)?$'
        
        if not re.match(url_pattern, url):
            raise ValueError(f"Invalid URL format: {url}")
        
        # Security checks - prevent dangerous URLs
        dangerous_patterns = [
            'javascript:',
            'data:',
            'file:',
            'ftp:',
            'localhost',
            '127.0.0.1',
            '0.0.0.0'
        ]
        
        url_lower = url.lower()
        for pattern in dangerous_patterns:
            if pattern in url_lower:
                raise ValueError(f"Potentially dangerous URL: {url}")
        
        # Limit URL length
        if len(url) > 500:
            raise ValueError("URL too long (max 500 characters)")
        
        return url
    
    def _validate_intensity_selection(self) -> bool:
        """Ensure intensity level selection is valid before generation."""
        try:
            intensity_value = self.intensity_var.get()
            IntensityLevel(intensity_value)
            return True
        except ValueError:
            self.logger.error(f"Invalid intensity level: {intensity_value}")
            self.show_error_message("Invalid Selection", "Please select a valid intensity level.")
            return False
    
    def _highlight_selected_category(self, selected_category: PayloadCategory):
        """Highlight the selected category button."""
        # Reset all buttons to normal state
        for category, button in self.category_buttons.items():
            button.state(['!pressed'])
        
        # Highlight selected button
        if selected_category in self.category_buttons:
            self.category_buttons[selected_category].state(['pressed'])
    
    def update_result_display(self, payloads: List[Payload]):
        """Display generated payloads in the results area with pagination."""
        self.logger.info(f"Updating results display with {len(payloads)} payloads")
        
        # Store all payloads for pagination
        self.all_payloads = payloads
        self.current_page = 0
        
        # Calculate pagination
        self._update_pagination_info()
        
        # Display first page
        self._display_current_page()
        
        self.logger.info("Results display updated with pagination")
    
    def _clear_results_efficiently(self):
        """Clear results area efficiently."""
        # Disable text widget updates temporarily
        self.results_text.config(state='normal')
        
        # Clear text content
        self.results_text.delete(1.0, tk.END)
        
        # Clear copy buttons
        self._clear_copy_buttons()
    
    def _batch_update_results(self, payloads: List[Payload], start_offset: int = 0):
        """Update results display in batches for better performance."""
        # Disable text widget updates during batch operation
        self.results_text.config(state='normal')
        
        # Build content string in memory first
        content_parts = []
        
        # Display all payloads on current page (no artificial limit)
        for i, payload in enumerate(payloads, start_offset + 1):
            header = f"--- Payload {i}: {payload.description} ---\n"
            content = f"{payload.content}\n\n"
            content_parts.append(header + content)
        
        # Insert all content at once
        full_content = ''.join(content_parts)
        self.results_text.insert(tk.END, full_content)
        
        # Create copy buttons efficiently
        self._create_copy_buttons_batch(payloads, start_offset)
        
        # Re-enable text widget
        self.results_text.config(state='disabled')  # Make read-only
    
    def _create_copy_buttons_batch(self, payloads: List[Payload], start_offset: int = 0):
        """Create copy buttons in batch for better performance."""
        # Create buttons in smaller batches to avoid UI freezing
        batch_size = 10
        
        for i in range(0, len(payloads), batch_size):
            batch = payloads[i:i + batch_size]
            
            # Schedule batch creation with proper offset
            self.root.after_idle(lambda b=batch, start=i, offset=start_offset: self._create_button_batch(b, start, offset))
    
    def _create_button_batch(self, batch: List[Payload], start_index: int, start_offset: int = 0):
        """Create a batch of copy buttons."""
        for j, payload in enumerate(batch):
            payload_index = start_offset + start_index + j + 1
            self._create_copy_button(payload_index, payload.content)
    
    def _optimize_widget_performance(self):
        """Apply performance optimizations to widgets."""
        # Configure text widget for better performance
        self.results_text.config(
            wrap=tk.WORD,
            undo=False,  # Disable undo for better performance
            maxundo=0,   # No undo history
            state='disabled'  # Read-only by default
        )
        
        # Configure scrollbar for smoother scrolling
        if hasattr(self.results_text, 'vbar'):
            self.results_text.vbar.config(jump=1)
    
    def _clear_copy_buttons(self):
        """Clear all copy buttons."""
        for widget in self.copy_buttons_frame.winfo_children():
            widget.destroy()
    
    def _create_copy_button(self, payload_index: int, payload_content: str):
        """Create a copy button for a specific payload."""
        btn = ttk.Button(
            self.copy_buttons_frame,
            text=f"Copy Payload {payload_index}",
            command=lambda: self._copy_to_clipboard(payload_content, payload_index)
        )
        btn.grid(row=0, column=payload_index-1, padx=5, pady=5)
    
    def _copy_to_clipboard(self, content: str, payload_index: int):
        """Copy payload content to clipboard."""
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.root.update()  # Ensure clipboard is updated
            
            # Show success message
            self._show_copy_success(payload_index)
            self.logger.info(f"Payload {payload_index} copied to clipboard")
            
        except tk.TclError as e:
            # Clipboard access error - provide fallback
            self.logger.warning(f"Clipboard access failed: {e}")
            self._show_manual_copy_fallback(content, payload_index)
            
        except Exception as e:
            error_msg = f"Failed to copy payload to clipboard: {str(e)}"
            self.logger.error(error_msg)
            self.show_error_message("Copy Error", error_msg)
    
    def _show_manual_copy_fallback(self, content: str, payload_index: int):
        """Show manual copy fallback when clipboard fails."""
        # Create a new window for manual copy
        fallback_window = tk.Toplevel(self.root)
        fallback_window.title(f"Manual Copy - Payload {payload_index}")
        fallback_window.geometry("600x400")
        
        # Instructions
        instructions = ttk.Label(
            fallback_window,
            text="Clipboard access failed. Please manually select and copy the text below:",
            wraplength=550
        )
        instructions.pack(pady=10)
        
        # Text area with payload content
        text_area = tk.Text(fallback_window, wrap=tk.WORD, height=15, width=70)
        text_area.pack(pady=10, padx=10, fill=tk.BOTH, expand=True)
        text_area.insert(1.0, content)
        text_area.select_range(1.0, tk.END)
        text_area.focus_set()
        
        # Close button
        close_btn = ttk.Button(
            fallback_window,
            text="Close",
            command=fallback_window.destroy
        )
        close_btn.pack(pady=10)
    
    def _show_copy_success(self, payload_index: int):
        """Show visual confirmation of successful copy."""
        # Create temporary success label
        success_label = ttk.Label(
            self.copy_buttons_frame,
            text=f"✓ Copied!",
            foreground="green"
        )
        success_label.grid(row=1, column=payload_index-1, padx=5)
        
        # Remove success label after 2 seconds
        self.root.after(2000, success_label.destroy)
    
    def show_error_message(self, title: str, message: str):
        """Show error message dialog."""
        self.logger.error(f"Showing error dialog: {title} - {message}")
        messagebox.showerror(title, message)
    
    def show_info_message(self, title: str, message: str):
        """Show info message dialog."""
        self.logger.info(f"Showing info dialog: {title} - {message}")
        messagebox.showinfo(title, message)
    
    def _update_pagination_info(self):
        """Update pagination information based on current payloads."""
        if not self.all_payloads:
            self.total_pages = 0
            self._update_pagination_controls()
            return
        
        # Calculate total pages
        self.total_pages = (len(self.all_payloads) + self.payloads_per_page - 1) // self.payloads_per_page
        
        # Ensure current page is valid
        if self.current_page >= self.total_pages:
            self.current_page = max(0, self.total_pages - 1)
        
        self._update_pagination_controls()
    
    def _update_pagination_controls(self):
        """Update pagination control states and labels."""
        if self.total_pages == 0:
            # No payloads
            self.page_label.config(text="No payloads")
            self.prev_button.config(state='disabled')
            self.next_button.config(state='disabled')
            return
        
        # Update page label
        start_payload = self.current_page * self.payloads_per_page + 1
        end_payload = min((self.current_page + 1) * self.payloads_per_page, len(self.all_payloads))
        page_text = f"Page {self.current_page + 1} of {self.total_pages} (Showing {start_payload}-{end_payload} of {len(self.all_payloads)} payloads)"
        self.page_label.config(text=page_text)
        
        # Update button states
        self.prev_button.config(state='normal' if self.current_page > 0 else 'disabled')
        self.next_button.config(state='normal' if self.current_page < self.total_pages - 1 else 'disabled')
    
    def _display_current_page(self):
        """Display the current page of payloads."""
        # Clear previous results
        self._clear_results_efficiently()
        
        if not self.all_payloads:
            self.results_text.insert(tk.END, "No payloads generated.")
            return
        
        # Calculate payload range for current page
        start_idx = self.current_page * self.payloads_per_page
        end_idx = min(start_idx + self.payloads_per_page, len(self.all_payloads))
        
        # Get payloads for current page
        current_page_payloads = self.all_payloads[start_idx:end_idx]
        
        # Display payloads
        self._batch_update_results(current_page_payloads, start_idx)
    
    def _on_previous_page(self):
        """Handle previous page button click."""
        if self.current_page > 0:
            self.current_page -= 1
            self._update_pagination_controls()
            self._display_current_page()
            self.logger.info(f"Navigated to page {self.current_page + 1}")
    
    def _on_next_page(self):
        """Handle next page button click."""
        if self.current_page < self.total_pages - 1:
            self.current_page += 1
            self._update_pagination_controls()
            self._display_current_page()
            self.logger.info(f"Navigated to page {self.current_page + 1}")
    
    def _on_per_page_changed(self, event=None):
        """Handle payloads per page change."""
        try:
            new_per_page = int(self.per_page_var.get())
            if new_per_page != self.payloads_per_page:
                self.payloads_per_page = new_per_page
                self._update_pagination_info()
                self._display_current_page()
                self.logger.info(f"Changed payloads per page to {new_per_page}")
        except ValueError:
            self.logger.warning("Invalid payloads per page value")
    
    def _go_to_page(self, page_number: int):
        """Navigate to a specific page."""
        if 0 <= page_number < self.total_pages:
            self.current_page = page_number
            self._update_pagination_controls()
            self._display_current_page()
            self.logger.info(f"Navigated to page {page_number + 1}")
    
    def _add_page_navigation_shortcuts(self):
        """Add keyboard shortcuts for page navigation."""
        # Bind keyboard shortcuts
        self.root.bind('<Control-Left>', lambda e: self._on_previous_page())
        self.root.bind('<Control-Right>', lambda e: self._on_next_page())
        self.root.bind('<Home>', lambda e: self._go_to_page(0))
        self.root.bind('<End>', lambda e: self._go_to_page(self.total_pages - 1) if self.total_pages > 0 else None)