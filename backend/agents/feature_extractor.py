"""
Feature Extraction Module
Extracts structured medical features from MRI data
"""

from typing import Dict, Any, List
import re
import random


class FeatureExtractor:
    """
    Agent 2: Medical Feature Extractor
    Simulates CNN output or extracts features from text reports.
    In production, this would use MedGemma for feature extraction.
    """
    
    FINDING_TYPES = {
        'stenosis': ['neural_foraminal_narrowing', 'spinal_canal_stenosis', 'subarticular_stenosis'],
        'disc': ['disc_herniation', 'disc_bulge', 'disc_desiccation', 'disc_height_loss'],
        'facet': ['facet_hypertrophy', 'facet_arthrosis'],
        'alignment': ['scoliosis', 'spondylolisthesis']
    }
    
    SEVERITY_KEYWORDS = {
        'severe': ['severe', 'marked', 'significant', 'complete', 'obliterated'],
        'moderate': ['moderate', 'moderately'],
        'mild': ['mild', 'minimal', 'slight', 'minor']
    }
    
    def __init__(self):
        self.findings: List[Dict[str, Any]] = []
        
    def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract medical features from input.
        
        Args:
            input_data: Validated input from InputHandler
            
        Returns:
            Dictionary of structured findings
        """
        if input_data["input_type"] == "image":
            return self._extract_from_image(input_data)
        else:
            return self._extract_from_text(input_data)
    
    def _extract_from_image(self, image_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Simulate CNN feature extraction from image.
        In production, this would call a vision model.
        """
        # Simulate deterministic findings for demo
        findings = [
            {
                "id": "finding_001",
                "category": "stenosis",
                "type": "neural_foraminal_narrowing",
                "level": "L4-L5",
                "side": "left",
                "description": "Moderate narrowing of left neural foramen",
                "confidence": 0.87,
                "source": "simulated_cnn"
            },
            {
                "id": "finding_002",
                "category": "disc",
                "type": "disc_desiccation",
                "level": "L5-S1",
                "side": "central",
                "description": "Mild disc desiccation",
                "confidence": 0.92,
                "source": "simulated_cnn"
            }
        ]
        
        return {
            "findings": findings,
            "metadata": {
                "total_findings": len(findings),
                "extraction_method": "simulated_cnn",
                "highest_severity_level": "L4-L5"
            }
        }
    
    def _extract_from_text(self, text_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract features from text report using pattern matching."""
        text = text_data["content"]
        findings = []
        finding_id = 1
        
        # Split by spinal levels
        level_pattern = r'(L\d-[LS]\d):([^L]+)'
        matches = re.findall(level_pattern, text)
        
        for level, description in matches:
            # Extract findings from each level
            level_findings = self._parse_level_description(level, description, finding_id)
            findings.extend(level_findings)
            finding_id += len(level_findings)
        
        # If no structured levels found, use simpler parsing
        if not findings:
            findings = self._simple_text_parsing(text)
        
        return {
            "findings": findings,
            "metadata": {
                "total_findings": len(findings),
                "extraction_method": "text_parsing",
                "highest_severity_level": findings[0]["level"] if findings else "N/A"
            }
        }
    
    def _parse_level_description(self, level: str, description: str, 
                                 start_id: int) -> List[Dict[str, Any]]:
        """Parse findings from a single level description."""
        findings = []
        desc_lower = description.lower()
        
        # Detect stenosis
        if 'stenosis' in desc_lower or 'narrowing' in desc_lower:
            finding_type = 'neural_foraminal_narrowing' if 'foramin' in desc_lower else 'spinal_canal_stenosis'
            side = self._detect_side(description)
            severity = self._detect_severity(description)
            
            findings.append({
                "id": f"finding_{start_id:03d}",
                "category": "stenosis",
                "type": finding_type,
                "level": level,
                "side": side,
                "description": description.strip(),
                "severity_hint": severity,
                "confidence": 0.85,
                "source": "text_extraction"
            })
            start_id += 1
        
        # Detect disc abnormalities
        if 'disc' in desc_lower:
            if 'herniation' in desc_lower or 'herniated' in desc_lower:
                finding_type = 'disc_herniation'
            elif 'bulge' in desc_lower or 'bulging' in desc_lower:
                finding_type = 'disc_bulge'
            elif 'desiccation' in desc_lower or 'desiccated' in desc_lower:
                finding_type = 'disc_desiccation'
            elif 'height loss' in desc_lower:
                finding_type = 'disc_height_loss'
            else:
                finding_type = 'disc_abnormality'
            
            findings.append({
                "id": f"finding_{start_id:03d}",
                "category": "disc",
                "type": finding_type,
                "level": level,
                "side": "central",
                "description": description.strip(),
                "severity_hint": self._detect_severity(description),
                "confidence": 0.88,
                "source": "text_extraction"
            })
            start_id += 1
        
        # Detect facet changes
        if 'facet' in desc_lower:
            findings.append({
                "id": f"finding_{start_id:03d}",
                "category": "facet",
                "type": "facet_hypertrophy" if 'hypertrophy' in desc_lower else "facet_arthrosis",
                "level": level,
                "side": self._detect_side(description),
                "description": description.strip(),
                "severity_hint": self._detect_severity(description),
                "confidence": 0.80,
                "source": "text_extraction"
            })
        
        return findings
    
    def _detect_side(self, text: str) -> str:
        """Detect laterality from text."""
        text_lower = text.lower()
        if 'bilateral' in text_lower:
            return 'bilateral'
        elif 'left' in text_lower:
            return 'left'
        elif 'right' in text_lower:
            return 'right'
        else:
            return 'central'
    
    def _detect_severity(self, text: str) -> str:
        """Detect severity level from text."""
        text_lower = text.lower()
        for severity, keywords in self.SEVERITY_KEYWORDS.items():
            if any(kw in text_lower for kw in keywords):
                return severity
        return 'unspecified'
    
    def _simple_text_parsing(self, text: str) -> List[Dict[str, Any]]:
        """Fallback simple parsing if structured format not detected."""
        # Return a generic finding
        return [{
            "id": "finding_001",
            "category": "general",
            "type": "unstructured_observation",
            "level": "multiple",
            "side": "central",
            "description": text[:200],  # First 200 chars
            "confidence": 0.70,
            "source": "simple_parsing"
        }]


# Example usage
if __name__ == "__main__":
    import json
    from input_handler import InputHandler
    
    handler = InputHandler()
    extractor = FeatureExtractor()
    
    sample_report = """
    L4-L5: Moderate disc desiccation. Moderate left neural foraminal narrowing 
    due to facet hypertrophy.
    L5-S1: Mild disc height loss.
    """
    
    input_result = handler.process(sample_report)
    features = extractor.process(input_result)
    print(json.dumps(features, indent=2))
