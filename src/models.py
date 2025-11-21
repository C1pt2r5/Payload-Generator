"""
Core Data Models and Enums

Defines the data structures used throughout the payload generator application.
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Dict, Optional


class PayloadCategory(Enum):
    """Enumeration of supported payload categories."""
    SQL_INJECTION = "sql_injection"
    XSS = "xss"
    BYPASS_404 = "bypass_404"
    ACCESS_BYPASS = "access_bypass"
    BROKEN_ACCESS_CONTROL = "broken_access_control"
    OWASP_TOP10 = "owasp_top10"
    
    @classmethod
    def get_display_name(cls, category):
        """Get user-friendly display name for a category."""
        display_names = {
            cls.SQL_INJECTION: "SQL Injection",
            cls.XSS: "XSS",
            cls.BYPASS_404: "404 Bypass",
            cls.ACCESS_BYPASS: "Access Bypass",
            cls.BROKEN_ACCESS_CONTROL: "Broken Access Control",
            cls.OWASP_TOP10: "OWASP Top 10"
        }
        return display_names.get(category, category.value)
    
    @classmethod
    def get_all_categories(cls):
        """Get all available payload categories."""
        return list(cls)


class IntensityLevel(Enum):
    """Enumeration of payload complexity levels."""
    BASIC = "basic"
    MEDIUM = "medium"
    ADVANCED = "advanced"
    
    @classmethod
    def get_display_name(cls, intensity):
        """Get user-friendly display name for an intensity level."""
        display_names = {
            cls.BASIC: "Basic",
            cls.MEDIUM: "Medium",
            cls.ADVANCED: "Advanced"
        }
        return display_names.get(intensity, intensity.value)
    
    @classmethod
    def get_all_levels(cls):
        """Get all available intensity levels."""
        return list(cls)


@dataclass
class Payload:
    """Data structure representing a generated payload."""
    content: str
    category: PayloadCategory
    intensity: IntensityLevel
    description: str
    tags: List[str]
    
    def __post_init__(self):
        """Validate payload data after initialization."""
        if not self.content:
            raise ValueError("Payload content cannot be empty")
        if not isinstance(self.category, PayloadCategory):
            raise ValueError("Category must be a PayloadCategory enum")
        if not isinstance(self.intensity, IntensityLevel):
            raise ValueError("Intensity must be an IntensityLevel enum")
        if not self.description:
            raise ValueError("Payload description cannot be empty")
        if not isinstance(self.tags, list):
            raise ValueError("Tags must be a list")
    
    def get_formatted_display(self):
        """Get formatted string for display in UI."""
        return f"{self.description}\n{self.content}"
    
    def get_copy_text(self):
        """Get text suitable for copying to clipboard."""
        return self.content


@dataclass
class CustomParameters:
    """Data structure for user-provided customization parameters."""
    parameter_names: List[str]
    custom_paths: List[str]
    target_url: str
    additional_params: Dict[str, str]
    
    def __post_init__(self):
        """Validate and clean custom parameters after initialization."""
        # Clean and validate parameter names
        if self.parameter_names:
            self.parameter_names = [name.strip() for name in self.parameter_names if name.strip()]
        else:
            self.parameter_names = []
        
        # Clean and validate custom paths
        if self.custom_paths:
            self.custom_paths = [path.strip() for path in self.custom_paths if path.strip()]
        else:
            self.custom_paths = []
        
        # Clean target URL
        if self.target_url:
            self.target_url = self.target_url.strip()
        else:
            self.target_url = ""
        
        # Ensure additional_params is a dictionary
        if not isinstance(self.additional_params, dict):
            self.additional_params = {}
    
    @classmethod
    def create_default(cls):
        """Create default CustomParameters with empty values."""
        return cls(
            parameter_names=[],
            custom_paths=[],
            target_url="",
            additional_params={}
        )
    
    def has_custom_data(self):
        """Check if any custom parameters are provided."""
        return (
            bool(self.parameter_names) or 
            bool(self.custom_paths) or 
            bool(self.target_url) or 
            bool(self.additional_params)
        )
    
    def get_parameter_substitutions(self):
        """Get dictionary of parameter substitutions for template processing."""
        substitutions = {}
        
        # Add parameter names
        if self.parameter_names:
            substitutions['param'] = self.parameter_names[0]  # Use first parameter as default
            for i, param in enumerate(self.parameter_names):
                substitutions[f'param{i+1}'] = param
        else:
            substitutions['param'] = 'id'  # Default parameter name
        
        # Add custom paths
        if self.custom_paths:
            substitutions['path'] = self.custom_paths[0]  # Use first path as default
            for i, path in enumerate(self.custom_paths):
                substitutions[f'path{i+1}'] = path
        else:
            substitutions['path'] = '/admin'  # Default path
        
        # Add target URL
        if self.target_url:
            substitutions['url'] = self.target_url
        else:
            substitutions['url'] = 'http://example.com'  # Default URL
        
        # Add additional parameters
        substitutions.update(self.additional_params)
        
        return substitutions


class PayloadGenerationError(Exception):
    """Custom exception for payload generation errors."""
    pass


class ValidationError(Exception):
    """Custom exception for validation errors."""
    pass