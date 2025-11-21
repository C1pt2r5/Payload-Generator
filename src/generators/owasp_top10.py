"""
OWASP Top 10 Payload Generator

Generates payloads covering OWASP Top 10 vulnerability categories.
"""

from typing import List
from .base_generator import BasePayloadGenerator
from ..models import Payload, PayloadCategory, IntensityLevel, CustomParameters, PayloadGenerationError
from ..templates.owasp_templates import OWASPTemplates


class OWASPTop10Generator(BasePayloadGenerator):
    """Generator for OWASP Top 10 payloads."""
    
    def __init__(self, category: PayloadCategory = PayloadCategory.OWASP_TOP10):
        """Initialize the OWASP Top 10 generator."""
        super().__init__(category)
    
    def get_available_techniques(self) -> List[str]:
        """Get list of available OWASP Top 10 techniques."""
        return [
            'broken_access_control',
            'crypto_failures', 
            'injection',
            'insecure_design',
            'security_misconfig',
            'vulnerable_components',
            'auth_failures'
        ]
    
    def generate_payloads(self, intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate OWASP Top 10 payloads for the specified parameters."""
        try:
            self.logger.info(f"Generating OWASP Top 10 payloads - Intensity: {intensity.value}")
            
            # Load templates for the specified intensity
            templates = self.load_templates(OWASPTemplates, intensity)
            
            payloads = []
            
            # Generate payloads for each OWASP category
            for technique, template_list in templates.items():
                technique_payloads = self._generate_technique_payloads(
                    technique, template_list, intensity, custom_params
                )
                payloads.extend(technique_payloads)
            
            # Log generation summary
            self.log_generation_summary(payloads, intensity, custom_params)
            
            return payloads
            
        except Exception as e:
            error_msg = f"Failed to generate OWASP Top 10 payloads: {str(e)}"
            self.logger.error(error_msg)
            raise PayloadGenerationError(error_msg) from e
    
    def _generate_technique_payloads(self, technique: str, templates: List[str], 
                                   intensity: IntensityLevel, custom_params: CustomParameters) -> List[Payload]:
        """Generate payloads for a specific OWASP Top 10 technique."""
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
        """Get description for an OWASP Top 10 technique."""
        descriptions = {
            'broken_access_control': 'OWASP A01:2021 - Broken Access Control',
            'crypto_failures': 'OWASP A02:2021 - Cryptographic Failures',
            'injection': 'OWASP A03:2021 - Injection',
            'insecure_design': 'OWASP A04:2021 - Insecure Design',
            'security_misconfig': 'OWASP A05:2021 - Security Misconfiguration',
            'vulnerable_components': 'OWASP A06:2021 - Vulnerable and Outdated Components',
            'auth_failures': 'OWASP A07:2021 - Identification and Authentication Failures'
        }
        return descriptions.get(technique, f'OWASP Top 10 - {technique.title()}')