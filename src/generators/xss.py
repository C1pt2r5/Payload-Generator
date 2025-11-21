"""
XSS (Cross-Site Scripting) Payload Generator

Generates XSS payloads for various attack techniques.
"""

from typing import List
from .base_generator import BasePayloadGenerator
from ..models import Payload, PayloadCategory, IntensityLevel, CustomParameters, PayloadGenerationError
from ..templates.xss_templates import XSSTemplates


class XSSGenerator(BasePayloadGenerator):
    """Generator for XSS payloads."""
    
    def __init__(self, category: PayloadCategory = PayloadCategory.XSS):
        """Initialize the XSS generator."""
        super().__init__(category)
    
    def get_available_techniques(self) -> List[str]:
        """Get list of available XSS techniques."""
        return ['reflected', 'stored', 'dom', 'bypass', 'url_targeted']
    
    def generate_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate XSS payloads for the specified parameters."""
        try:
            self.logger.info(f"Generating XSS payloads - Intensity: {intensity.value}")
            
            # Load templates for the specified intensity
            templates = self.load_templates(XSSTemplates, intensity)
            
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
            error_msg = f"Failed to generate XSS payloads: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def _generate_technique_payloads(self, technique: str, templates: List[str], 
                                   intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate payloads for a specific XSS technique."""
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
        """Get description for an XSS technique."""
        descriptions = {
            'reflected': 'XSS - Reflected',
            'stored': 'XSS - Stored/Persistent',
            'dom': 'XSS - DOM-based',
            'bypass': 'XSS - Filter Bypass',
            'url_targeted': 'XSS - URL Targeted'
        }
        return descriptions.get(technique, f'XSS - {technique.title()}')
    
    def generate_reflected_xss(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate reflected XSS payloads."""
        templates = XSSTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('reflected', templates['reflected'], intensity, custom_params)
    
    def generate_stored_xss(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate stored XSS payloads."""
        templates = XSSTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('stored', templates['stored'], intensity, custom_params)
    
    def generate_dom_xss(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate DOM-based XSS payloads."""
        templates = XSSTemplates.get_templates_by_intensity(intensity)
        return self._generate_technique_payloads('dom', templates['dom'], intensity, custom_params)