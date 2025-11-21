"""
404 Bypass Payload Generator

Generates payloads for bypassing 404 errors and directory restrictions.
"""

from typing import List
from .base_generator import BasePayloadGenerator
from ..models import Payload, PayloadCategory, IntensityLevel, CustomParameters, PayloadGenerationError
from ..templates.bypass_templates import BypassTemplates


class Bypass404Generator(BasePayloadGenerator):
    """Generator for 404 bypass payloads."""
    
    def __init__(self, category: PayloadCategory = PayloadCategory.BYPASS_404):
        """Initialize the 404 bypass generator."""
        super().__init__(category)
    
    def get_available_techniques(self) -> List[str]:
        """Get list of available 404 bypass techniques."""
        return ['bypass_404', 'path_traversal']
    
    def generate_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate 404 bypass payloads for the specified parameters."""
        try:
            self.logger.info(f"Generating 404 bypass payloads - Intensity: {intensity.value}")
            
            # Load templates for the specified intensity
            templates = self.load_templates(BypassTemplates, intensity)
            
            payloads = []
            
            # Generate payloads for relevant techniques
            relevant_techniques = ['bypass_404', 'path_traversal']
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
            error_msg = f"Failed to generate 404 bypass payloads: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def _generate_technique_payloads(self, technique: str, templates: List[str], 
                                   intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate payloads for a specific 404 bypass technique."""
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
        """Get description for a 404 bypass technique."""
        descriptions = {
            'bypass_404': '404 Bypass - Directory Traversal',
            'path_traversal': '404 Bypass - Path Manipulation'
        }
        return descriptions.get(technique, f'404 Bypass - {technique.title()}')