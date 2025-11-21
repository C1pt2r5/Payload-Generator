"""
SQL Injection Payload Generator

Generates SQL injection payloads for various attack techniques.
"""

from typing import List
from .base_generator import BasePayloadGenerator
from ..models import Payload, PayloadCategory, IntensityLevel, CustomParameters, PayloadGenerationError
from ..templates.sql_templates import SQLInjectionTemplates


class SQLInjectionGenerator(BasePayloadGenerator):
    """Generator for SQL injection payloads."""
    
    def __init__(self, category: PayloadCategory = PayloadCategory.SQL_INJECTION):
        """Initialize the SQL injection generator."""
        super().__init__(category)
    
    def get_available_techniques(self) -> List[str]:
        """Get list of available SQL injection techniques."""
        return ['union', 'boolean', 'time', 'error', 'url_targeted']
    
    def generate_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate SQL injection payloads for the specified parameters."""
        try:
            self.logger.info(f"Generating SQL injection payloads - Intensity: {intensity.value}")
            
            # Load templates for the specified intensity
            templates = self.load_templates(SQLInjectionTemplates, intensity)
            
            payloads = []
            
            # Generate payloads for each technique
            for technique, template_list in templates.items():
                technique_payloads = self._generate_technique_payloads(
                    technique, template_list, intensity, custom_params
                )
                payloads.extend(technique_payloads)
            
            # Log generation summary
            self.log_generation_summary(payloads, intensity, custom_params)
            
            return payloads
            
        except Exception as e:
            error_msg = f"Failed to generate SQL injection payloads: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def _generate_technique_payloads(self, technique: str, templates: List[str], 
                                   intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate payloads for a specific SQL injection technique."""
        payloads = []
        
        for template in templates:
            try:
                # Apply custom parameters if provided
                if custom_params.has_custom_data():
                    content = self.apply_custom_parameters(template, custom_params)
                else:
                    content = template
                
                # Validate payload content
                if not self.validate_payload_content(content):
                    self.logger.warning(f"Skipping invalid payload: {content[:50]}...")
                    continue
                
                # Sanitize content
                content = self.sanitize_payload_content(content)
                
                # Create payload object
                description = self._get_technique_description(technique)
                tags = [self.category.value, technique, intensity.value]
                
                payload = self.create_payload_object(
                    content=content,
                    technique=technique,
                    intensity=intensity,
                    description=description,
                    tags=tags
                )
                
                payloads.append(payload)
                
            except Exception as e:
                self.logger.warning(f"Failed to generate payload from template '{template[:50]}...': {str(e)}")
                continue
        
        self.logger.debug(f"Generated {len(payloads)} payloads for technique: {technique}")
        return payloads
    
    def _get_technique_description(self, technique: str) -> str:
        """Get description for a SQL injection technique."""
        descriptions = {
            'union': 'SQL Injection - Union-based',
            'boolean': 'SQL Injection - Boolean-based Blind',
            'time': 'SQL Injection - Time-based Blind',
            'error': 'SQL Injection - Error-based',
            'url_targeted': 'SQL Injection - URL Targeted'
        }
        return descriptions.get(technique, f'SQL Injection - {technique.title()}')
    
    def generate_union_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate union-based SQL injection payloads."""
        templates = SQLInjectionTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('union', templates['union'], intensity, custom_params)
    
    def generate_boolean_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate boolean-based blind SQL injection payloads."""
        templates = SQLInjectionTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('boolean', templates['boolean'], intensity, custom_params)
    
    def generate_time_based_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate time-based blind SQL injection payloads."""
        templates = SQLInjectionTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('time', templates['time'], intensity, custom_params)
    
    def generate_error_based_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate error-based SQL injection payloads."""
        templates = SQLInjectionTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('error', templates['error'], intensity, custom_params)