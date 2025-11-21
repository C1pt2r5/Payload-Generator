"""
Payload Generation Engine

Coordinates all payload generators and provides the main interface for payload generation.
"""

import logging
from typing import List, Dict, Any, Optional
import time

from .models import (
    Payload, PayloadCategory, IntensityLevel, CustomParameters, 
    PayloadGenerationError, ValidationError
)
from .generators.base_generator import generator_registry
from .generators.sql_injection import SQLInjectionGenerator
from .generators.xss import XSSGenerator
from .generators.access_bypass import AccessBypassGenerator
from .generators.bypass_404 import Bypass404Generator
from .generators.broken_access_control import BrokenAccessControlGenerator
from .generators.owasp_top10 import OWASPTop10Generator


class PayloadEngine:
    """Main payload generation engine that coordinates all generators."""
    
    def __init__(self):
        """Initialize the payload engine and register all generators."""
        self.logger = logging.getLogger(__name__)
        self.logger.info("Initializing Payload Engine")
        
        # Register all available generators
        self._register_generators()
        
        # Performance tracking
        self._generation_stats = {
            'total_generations': 0,
            'total_payloads': 0,
            'avg_generation_time': 0.0,
            'by_category': {}
        }
        
        # Caching for performance optimization
        self._payload_cache = {}
        self._template_cache = {}
        self._generator_instances = {}
        
        # Performance optimization settings
        self._cache_enabled = True
        self._max_cache_size = 1000
        self._cache_ttl = 300  # 5 minutes
        
        self.logger.info("Payload Engine initialized successfully")
    
    def _register_generators(self):
        """Register all payload generators with the registry."""
        try:
            # Register each generator class with its corresponding category
            generator_registry.register_generator(PayloadCategory.SQL_INJECTION, SQLInjectionGenerator)
            generator_registry.register_generator(PayloadCategory.XSS, XSSGenerator)
            generator_registry.register_generator(PayloadCategory.ACCESS_BYPASS, AccessBypassGenerator)
            generator_registry.register_generator(PayloadCategory.BYPASS_404, Bypass404Generator)
            generator_registry.register_generator(PayloadCategory.BROKEN_ACCESS_CONTROL, BrokenAccessControlGenerator)
            generator_registry.register_generator(PayloadCategory.OWASP_TOP10, OWASPTop10Generator)
            
            self.logger.info(f"Registered {len(generator_registry.get_available_categories())} payload generators")
            
        except Exception as e:
            error_msg = f"Failed to register generators: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def generate_payloads(self, category: PayloadCategory, intensity: IntensityLevel = IntensityLevel.MEDIUM, 
                         custom_params: Optional[CustomParameters] = None) -> List[Payload]:
        """
        Generate payloads for the specified category and parameters.
        
        Args:
            category: The payload category to generate
            intensity: The complexity level for generated payloads
            custom_params: Optional custom parameters for payload generation
            
        Returns:
            List of generated Payload objects
            
        Raises:
            PayloadGenerationError: If payload generation fails
            ValidationError: If input parameters are invalid
        """
        start_time = time.time()
        
        try:
            # Validate inputs
            self._validate_generation_inputs(category, intensity, custom_params)
            
            # Use default custom parameters if none provided
            if custom_params is None:
                custom_params = CustomParameters.create_default()
            
            # Check cache first (only for default parameters to avoid complexity)
            cache_key = self._get_cache_key(category, intensity, custom_params)
            if self._cache_enabled and self._is_default_params(custom_params):
                cached_payloads = self._get_cached_payloads(cache_key)
                if cached_payloads is not None:
                    generation_time = time.time() - start_time
                    self.logger.info(f"Retrieved {len(cached_payloads)} cached payloads in {generation_time:.3f}s")
                    return cached_payloads
            
            self.logger.info(f"Generating payloads - Category: {category.value}, Intensity: {intensity.value}")
            
            # Get the appropriate generator (with caching)
            generator = self.get_category_generator(category)
            
            # Generate payloads
            payloads = generator.generate_payloads(intensity, custom_params)
            
            # Apply intensity filtering if needed
            filtered_payloads = self.apply_intensity_filter(payloads, intensity)
            
            # Cache results for default parameters
            if self._cache_enabled and self._is_default_params(custom_params):
                self._cache_payloads(cache_key, filtered_payloads)
            
            # Update statistics
            generation_time = time.time() - start_time
            self._update_generation_stats(category, len(filtered_payloads), generation_time)
            
            self.logger.info(f"Successfully generated {len(filtered_payloads)} payloads in {generation_time:.2f}s")
            
            return filtered_payloads
            
        except Exception as e:
            error_msg = f"Failed to generate payloads for {category.value}: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def get_category_generator(self, category: PayloadCategory):
        """
        Get the generator instance for the specified category.
        
        Args:
            category: The payload category
            
        Returns:
            Generator instance for the category
            
        Raises:
            PayloadGenerationError: If no generator is available for the category
        """
        try:
            # Use cached generator instance if available
            if category in self._generator_instances:
                return self._generator_instances[category]
            
            # Get new generator instance and cache it
            generator = generator_registry.get_generator(category)
            self._generator_instances[category] = generator
            
            return generator
        except Exception as e:
            error_msg = f"No generator available for category: {category.value}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def apply_intensity_filter(self, payloads: List[Payload], intensity: IntensityLevel) -> List[Payload]:
        """
        Apply intensity-based filtering to payloads.
        
        Args:
            payloads: List of payloads to filter
            intensity: Target intensity level
            
        Returns:
            Filtered list of payloads
        """
        if not payloads:
            return payloads
        
        # Filter based on intensity level
        if intensity == IntensityLevel.BASIC:
            # For basic, prefer shorter, simpler payloads
            filtered = [p for p in payloads if len(p.content) <= 100]
            if not filtered:  # If no payloads meet criteria, return first few
                filtered = payloads[:10]
        elif intensity == IntensityLevel.MEDIUM:
            # For medium, prefer moderate complexity
            filtered = [p for p in payloads if len(p.content) <= 500]
            if not filtered:
                filtered = payloads[:20]
        else:  # ADVANCED
            # For advanced, return all payloads
            filtered = payloads
        
        self.logger.debug(f"Filtered {len(payloads)} payloads to {len(filtered)} for intensity: {intensity.value}")
        return filtered
    
    def get_available_categories(self) -> List[PayloadCategory]:
        """
        Get list of available payload categories.
        
        Returns:
            List of available payload categories
        """
        return generator_registry.get_available_categories()
    
    def get_category_techniques(self, category: PayloadCategory) -> List[str]:
        """
        Get available techniques for a specific category.
        
        Args:
            category: The payload category
            
        Returns:
            List of available technique names
            
        Raises:
            PayloadGenerationError: If category is not available
        """
        try:
            generator = self.get_category_generator(category)
            return generator.get_available_techniques()
        except Exception as e:
            error_msg = f"Failed to get techniques for category {category.value}: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def validate_custom_parameters(self, custom_params: CustomParameters) -> bool:
        """
        Validate custom parameters for payload generation.
        
        Args:
            custom_params: Custom parameters to validate
            
        Returns:
            True if parameters are valid
            
        Raises:
            ValidationError: If parameters are invalid
        """
        try:
            # Validate parameter names
            if custom_params.parameter_names:
                for param in custom_params.parameter_names:
                    if not param or not isinstance(param, str):
                        raise ValidationError(f"Invalid parameter name: {param}")
                    if len(param) > 100:
                        raise ValidationError(f"Parameter name too long: {param}")
            
            # Validate custom paths
            if custom_params.custom_paths:
                for path in custom_params.custom_paths:
                    if not path or not isinstance(path, str):
                        raise ValidationError(f"Invalid custom path: {path}")
                    if len(path) > 500:
                        raise ValidationError(f"Custom path too long: {path}")
            
            # Validate target URL
            if custom_params.target_url:
                if len(custom_params.target_url) > 1000:
                    raise ValidationError("Target URL too long")
            
            return True
            
        except ValidationError:
            raise
        except Exception as e:
            raise ValidationError(f"Parameter validation failed: {str(e)}") from e
    
    def get_generation_statistics(self) -> Dict[str, Any]:
        """
        Get payload generation statistics.
        
        Returns:
            Dictionary containing generation statistics
        """
        return self._generation_stats.copy()
    
    def reset_statistics(self):
        """Reset generation statistics."""
        self._generation_stats = {
            'total_generations': 0,
            'total_payloads': 0,
            'avg_generation_time': 0.0,
            'by_category': {}
        }
        self.logger.info("Generation statistics reset")
    
    def _validate_generation_inputs(self, category: PayloadCategory, intensity: IntensityLevel, 
                                  custom_params: Optional[CustomParameters]):
        """Validate inputs for payload generation."""
        if not isinstance(category, PayloadCategory):
            raise ValidationError(f"Invalid category: {category}")
        
        if not isinstance(intensity, IntensityLevel):
            raise ValidationError(f"Invalid intensity: {intensity}")
        
        if custom_params is not None:
            self.validate_custom_parameters(custom_params)
    
    def _update_generation_stats(self, category: PayloadCategory, payload_count: int, generation_time: float):
        """Update generation statistics."""
        self._generation_stats['total_generations'] += 1
        self._generation_stats['total_payloads'] += payload_count
        
        # Update average generation time
        total_gens = self._generation_stats['total_generations']
        current_avg = self._generation_stats['avg_generation_time']
        self._generation_stats['avg_generation_time'] = (
            (current_avg * (total_gens - 1) + generation_time) / total_gens
        )
        
        # Update category-specific stats
        category_key = category.value
        if category_key not in self._generation_stats['by_category']:
            self._generation_stats['by_category'][category_key] = {
                'generations': 0,
                'payloads': 0,
                'avg_time': 0.0
            }
        
        cat_stats = self._generation_stats['by_category'][category_key]
        cat_stats['generations'] += 1
        cat_stats['payloads'] += payload_count
        cat_stats['avg_time'] = (
            (cat_stats['avg_time'] * (cat_stats['generations'] - 1) + generation_time) / 
            cat_stats['generations']
        )
    
    def _get_cache_key(self, category: PayloadCategory, intensity: IntensityLevel, 
                      custom_params: CustomParameters) -> str:
        """Generate cache key for payload generation parameters."""
        return f"{category.value}_{intensity.value}_{hash(str(custom_params))}"
    
    def _is_default_params(self, custom_params: CustomParameters) -> bool:
        """Check if custom parameters are default (empty)."""
        return (not custom_params.parameter_names and 
                not custom_params.custom_paths and 
                not custom_params.target_url and 
                not custom_params.additional_params)
    
    def _get_cached_payloads(self, cache_key: str) -> Optional[List[Payload]]:
        """Get cached payloads if available and not expired."""
        if cache_key not in self._payload_cache:
            return None
        
        cached_data = self._payload_cache[cache_key]
        current_time = time.time()
        
        # Check if cache entry is expired
        if current_time - cached_data['timestamp'] > self._cache_ttl:
            del self._payload_cache[cache_key]
            return None
        
        return cached_data['payloads']
    
    def _cache_payloads(self, cache_key: str, payloads: List[Payload]):
        """Cache generated payloads."""
        # Implement LRU-style cache management
        if len(self._payload_cache) >= self._max_cache_size:
            # Remove oldest entry
            oldest_key = min(self._payload_cache.keys(), 
                           key=lambda k: self._payload_cache[k]['timestamp'])
            del self._payload_cache[oldest_key]
        
        self._payload_cache[cache_key] = {
            'payloads': payloads,
            'timestamp': time.time()
        }
    
    def clear_cache(self):
        """Clear all cached data."""
        self._payload_cache.clear()
        self._template_cache.clear()
        self._generator_instances.clear()
        self.logger.info("All caches cleared")
    
    def set_cache_enabled(self, enabled: bool):
        """Enable or disable caching."""
        self._cache_enabled = enabled
        if not enabled:
            self.clear_cache()
        self.logger.info(f"Caching {'enabled' if enabled else 'disabled'}")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            'enabled': self._cache_enabled,
            'payload_cache_size': len(self._payload_cache),
            'template_cache_size': len(self._template_cache),
            'generator_instances': len(self._generator_instances),
            'max_cache_size': self._max_cache_size,
            'cache_ttl': self._cache_ttl
        }