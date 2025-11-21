"""
Base Payload Generator Class

Abstract base class providing common functionality for all payload generators.
"""

from abc import ABC, abstractmethod
from typing import List, Dict, Any
import logging
import re

from ..models import Payload, PayloadCategory, IntensityLevel, CustomParameters, PayloadGenerationError


class BasePayloadGenerator(ABC):
    """Abstract base class for all payload generators."""
    
    def __init__(self, category: PayloadCategory):
        """Initialize the base generator with a payload category."""
        self.category = category
        self.logger = logging.getLogger(f"{__name__}.{category.value}")
        self.logger.info(f"Initialized {category.value} generator")
    
    @abstractmethod
    def generate_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """
        Generate payloads for the specified intensity level and custom parameters.
        
        Args:
            intensity: The complexity level for generated payloads
            custom_params: User-provided customization parameters
            
        Returns:
            List of generated Payload objects
            
        Raises:
            PayloadGenerationError: If payload generation fails
        """
        pass
    
    @abstractmethod
    def get_available_techniques(self) -> List[str]:
        """
        Get list of available attack techniques for this generator.
        
        Returns:
            List of technique names
        """
        pass
    
    def load_templates(self, template_class, intensity: IntensityLevel) -> Dict[str, List[str]]:
        """
        Load payload templates from a template class for the specified intensity.
        
        Args:
            template_class: The template class containing payload patterns
            intensity: The intensity level to load templates for
            
        Returns:
            Dictionary mapping technique names to lists of template strings
            
        Raises:
            PayloadGenerationError: If template loading fails
        """
        try:
            self.logger.debug(f"Loading templates for intensity: {intensity.value}")
            templates = template_class.get_templates_by_intensity(intensity)
            
            # Validate that templates were loaded
            if not templates:
                raise PayloadGenerationError(f"No templates found for intensity: {intensity.value}")
            
            # Log template counts
            for technique, template_list in templates.items():
                self.logger.debug(f"Loaded {len(template_list)} templates for technique: {technique}")
            
            return templates
            
        except Exception as e:
            error_msg = f"Failed to load templates for {self.category.value}: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def apply_custom_parameters(self, template: str, custom_params: CustomParameters) -> str:
        """
        Apply custom parameter substitutions to a payload template.
        
        Args:
            template: The payload template string
            custom_params: Custom parameters for substitution
            
        Returns:
            Template with custom parameters applied
        """
        try:
            # Get parameter substitutions
            substitutions = custom_params.get_parameter_substitutions()
            
            # Add URL-specific substitutions
            if custom_params.target_url:
                import base64
                # Add base64 encoded URL for advanced payloads
                url_base64 = base64.b64encode(custom_params.target_url.encode()).decode()
                substitutions['url_base64'] = url_base64
                
                # Extract domain from URL for domain-specific payloads
                try:
                    from urllib.parse import urlparse
                    parsed = urlparse(custom_params.target_url)
                    substitutions['domain'] = parsed.netloc
                    substitutions['scheme'] = parsed.scheme
                    substitutions['path'] = parsed.path or '/'
                except Exception:
                    # Fallback if URL parsing fails
                    substitutions['domain'] = 'example.com'
                    substitutions['scheme'] = 'https'
                    substitutions['path'] = '/'
            
            # Apply substitutions
            result = template
            for key, value in substitutions.items():
                # Replace placeholder patterns like {key}
                placeholder_pattern = f"{{{key}}}"
                result = result.replace(placeholder_pattern, str(value))
            
            self.logger.debug(f"Applied custom parameters to template: {template[:50]}...")
            return result
            
        except Exception as e:
            self.logger.warning(f"Failed to apply custom parameters to template: {str(e)}")
            # Return original template if substitution fails
            return template
    
    def filter_by_intensity(self, payloads: List[str], intensity: IntensityLevel) -> List[str]:
        """
        Filter payloads based on intensity level requirements.
        
        Args:
            payloads: List of payload strings to filter
            intensity: Target intensity level
            
        Returns:
            Filtered list of payloads appropriate for the intensity level
        """
        if intensity == IntensityLevel.BASIC:
            # For basic level, return simpler payloads (shorter, fewer special characters)
            return [p for p in payloads if len(p) <= 100 and p.count('(') <= 2]
        elif intensity == IntensityLevel.MEDIUM:
            # For medium level, return moderate complexity payloads
            return [p for p in payloads if len(p) <= 300]
        else:  # ADVANCED
            # For advanced level, return all payloads
            return payloads
    
    def create_payload_object(self, content: str, technique: str, intensity: IntensityLevel, 
                            description: str = None, tags: List[str] = None) -> Payload:
        """
        Create a Payload object from template content.
        
        Args:
            content: The payload content string
            technique: The attack technique name
            intensity: The intensity level
            description: Optional description of the payload
            tags: Optional list of tags for the payload
            
        Returns:
            Payload object
        """
        if description is None:
            description = f"{self.category.get_display_name(self.category)} - {technique.title()}"
        
        if tags is None:
            tags = [self.category.value, technique, intensity.value]
        
        return Payload(
            content=content,
            category=self.category,
            intensity=intensity,
            description=description,
            tags=tags
        )
    
    def validate_payload_content(self, content: str) -> bool:
        """
        Validate that payload content is safe and appropriate.
        
        Args:
            content: The payload content to validate
            
        Returns:
            True if content is valid, False otherwise
        """
        if not content or not content.strip():
            return False
        
        # Check for extremely long payloads that might cause issues
        if len(content) > 10000:
            self.logger.warning(f"Payload content is very long ({len(content)} characters)")
            return False
        
        # Additional validation can be added here
        return True
    
    def sanitize_payload_content(self, content: str) -> str:
        """
        Sanitize payload content to ensure it's safe for display and copying.
        
        Args:
            content: The payload content to sanitize
            
        Returns:
            Sanitized payload content
        """
        # Remove any null bytes
        content = content.replace('\x00', '')
        
        # Normalize line endings
        content = content.replace('\r\n', '\n').replace('\r', '\n')
        
        # Trim excessive whitespace
        content = content.strip()
        
        return content
    
    def get_payload_statistics(self, payloads: List[Payload]) -> Dict[str, Any]:
        """
        Get statistics about generated payloads.
        
        Args:
            payloads: List of generated payloads
            
        Returns:
            Dictionary containing payload statistics
        """
        if not payloads:
            return {'total': 0, 'by_technique': {}, 'by_intensity': {}}
        
        stats = {
            'total': len(payloads),
            'by_technique': {},
            'by_intensity': {},
            'avg_length': sum(len(p.content) for p in payloads) / len(payloads),
            'min_length': min(len(p.content) for p in payloads),
            'max_length': max(len(p.content) for p in payloads)
        }
        
        # Count by technique (extracted from tags)
        for payload in payloads:
            technique_tags = [tag for tag in payload.tags if tag not in [self.category.value, 'basic', 'medium', 'advanced']]
            for technique in technique_tags:
                stats['by_technique'][technique] = stats['by_technique'].get(technique, 0) + 1
        
        # Count by intensity
        for payload in payloads:
            intensity = payload.intensity.value
            stats['by_intensity'][intensity] = stats['by_intensity'].get(intensity, 0) + 1
        
        return stats
    
    def log_generation_summary(self, payloads: List[Payload], intensity: IntensityLevel, 
                             custom_params: CustomParameters):
        """
        Log a summary of payload generation results.
        
        Args:
            payloads: Generated payloads
            intensity: Target intensity level
            custom_params: Custom parameters used
        """
        stats = self.get_payload_statistics(payloads)
        
        self.logger.info(f"Generated {stats['total']} payloads for {self.category.value}")
        self.logger.info(f"Intensity: {intensity.value}")
        self.logger.info(f"Custom parameters provided: {custom_params.has_custom_data()}")
        
        if stats['by_technique']:
            self.logger.debug(f"Payloads by technique: {stats['by_technique']}")
        
        self.logger.debug(f"Payload length stats - Avg: {stats['avg_length']:.1f}, "
                         f"Min: {stats['min_length']}, Max: {stats['max_length']}")


class PayloadGeneratorRegistry:
    """Registry for managing payload generators."""
    
    def __init__(self):
        """Initialize the generator registry."""
        self._generators = {}
        self.logger = logging.getLogger(__name__)
    
    def register_generator(self, category: PayloadCategory, generator_class):
        """
        Register a payload generator for a specific category.
        
        Args:
            category: The payload category
            generator_class: The generator class to register
        """
        self._generators[category] = generator_class
        self.logger.debug(f"Registered generator for category: {category.value}")
    
    def get_generator(self, category: PayloadCategory) -> BasePayloadGenerator:
        """
        Get a generator instance for the specified category.
        
        Args:
            category: The payload category
            
        Returns:
            Generator instance
            
        Raises:
            PayloadGenerationError: If no generator is registered for the category
        """
        if category not in self._generators:
            raise PayloadGenerationError(f"No generator registered for category: {category.value}")
        
        generator_class = self._generators[category]
        return generator_class(category)
    
    def get_available_categories(self) -> List[PayloadCategory]:
        """
        Get list of available payload categories.
        
        Returns:
            List of registered payload categories
        """
        return list(self._generators.keys())


# Global registry instance
generator_registry = PayloadGeneratorRegistry()