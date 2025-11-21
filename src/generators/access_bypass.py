"""
Access Bypass Payload Generator

Generates payloads for authentication and authorization bypass attacks.
"""

from typing import List
from .base_generator import BasePayloadGenerator
from ..models import Payload, PayloadCategory, IntensityLevel, CustomParameters, PayloadGenerationError
from ..templates.bypass_templates import BypassTemplates


class AccessBypassGenerator(BasePayloadGenerator):
    """Generator for access bypass payloads."""
    
    def __init__(self, category: PayloadCategory = PayloadCategory.ACCESS_BYPASS):
        """Initialize the access bypass generator."""
        super().__init__(category)
    
    def get_available_techniques(self) -> List[str]:
        """Get list of available access bypass techniques."""
        return ['access_bypass', 'method_override', 'path_traversal']
    
    def generate_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate access bypass payloads for the specified parameters."""
        try:
            self.logger.info(f"Generating access bypass payloads - Intensity: {intensity.value}")
            
            # Load templates for the specified intensity
            templates = self.load_templates(BypassTemplates, intensity)
            
            payloads = []
            
            # Generate payloads for relevant techniques
            relevant_techniques = ['access_bypass', 'method_override', 'path_traversal']
            for technique in relevant_techniques:
                if technique in templates:
                    technique_payloads = self._generate_technique_payloads(
                        technique, templates[technique], intensity, custom_params
                    )
                    payloads.extend(technique_payloads)
            
            # Log generation summary
            self.log_generation_summary(payloads, intensity, custom_params)
            
            return payloads
            
        except Exception as e:
            error_msg = f"Failed to generate access bypass payloads: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def _generate_technique_payloads(self, technique: str, templates: List[str], 
                                   intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate payloads for a specific access bypass technique."""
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
        """Get description for an access bypass technique."""
        descriptions = {
            'access_bypass': 'Access Bypass - Authentication',
            'method_override': 'Access Bypass - HTTP Method Override',
            'path_traversal': 'Access Bypass - Path Traversal'
        }
        return descriptions.get(technique, f'Access Bypass - {technique.title()}')
    
    def generate_auth_bypass(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate authentication bypass payloads."""
        templates = BypassTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('access_bypass', templates['access_bypass'], intensity, custom_params)
    
    def generate_path_traversal(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate path traversal payloads."""
        templates = BypassTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('path_traversal', templates['path_traversal'], intensity, custom_params)
    
    def generate_parameter_pollution(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate HTTP parameter pollution payloads."""
        templates = BypassTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('method_override', templates['method_override'], intensity, custom_params)