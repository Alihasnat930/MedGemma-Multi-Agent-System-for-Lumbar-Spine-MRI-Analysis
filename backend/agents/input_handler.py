"""
Input Handler Module
Validates and processes input data (MRI images or text reports)
"""

from typing import Dict, Any, Optional
from pathlib import Path
import json


class InputHandler:
    """
    Agent 1: Input Parser and Validator
    Accepts MRI image paths or synthetic text reports and validates them.
    """
    
    SUPPORTED_IMAGE_FORMATS = ['.png', '.jpg', '.jpeg', '.dcm']
    SPINAL_LEVELS = ['L1-L2', 'L2-L3', 'L3-L4', 'L4-L5', 'L5-S1']
    
    def __init__(self):
        self.input_type: Optional[str] = None
        self.content: Optional[str] = None
        
    def process(self, input_data: str) -> Dict[str, Any]:
        """
        Process input data (file path or text report).
        
        Args:
            input_data: Either a file path to MRI image or text report content
            
        Returns:
            Structured dictionary with validated input
            
        Raises:
            ValueError: If input is invalid
        """
        # Check if input is a file path
        if self._is_file_path(input_data):
            return self._process_file(input_data)
        else:
            return self._process_text(input_data)
    
    def _is_file_path(self, data: str) -> bool:
        """Check if input appears to be a file path."""
        return '\n' not in data and (
            Path(data).exists() or 
            any(ext in data.lower() for ext in self.SUPPORTED_IMAGE_FORMATS)
        )
    
    def _process_file(self, file_path: str) -> Dict[str, Any]:
        """Process file input (image or text file)."""
        path = Path(file_path)
        
        if not path.exists():
            raise ValueError(f"File not found: {file_path}")
        
        suffix = path.suffix.lower()
        
        if suffix in self.SUPPORTED_IMAGE_FORMATS:
            self.input_type = "image"
            return {
                "input_type": "image",
                "file_path": str(path.absolute()),
                "format": suffix,
                "content_description": "MRI image file (to be processed by vision model)",
                "metadata": {
                    "scan_levels": self.SPINAL_LEVELS,
                    "requires_vision_processing": True
                }
            }
        elif suffix == '.txt':
            with open(path, 'r', encoding='utf-8') as f:
                text_content = f.read()
            return self._process_text(text_content)
        else:
            raise ValueError(f"Unsupported file format: {suffix}")
    
    def _process_text(self, text: str) -> Dict[str, Any]:
        """Process text report input."""
        if not text or len(text.strip()) < 10:
            raise ValueError("Text input too short or empty")
        
        self.input_type = "text"
        self.content = text
        
        # Detect mentioned spinal levels
        mentioned_levels = [level for level in self.SPINAL_LEVELS 
                          if level in text or level.replace('-', '/') in text]
        
        return {
            "input_type": "text_report",
            "content": text.strip(),
            "format": "text",
            "metadata": {
                "scan_levels": mentioned_levels if mentioned_levels else self.SPINAL_LEVELS,
                "char_count": len(text),
                "requires_vision_processing": False
            }
        }
    
    def validate_output(self, output: Dict[str, Any]) -> bool:
        """Validate the structured output."""
        required_fields = ["input_type", "content", "metadata"]
        
        if not all(field in output for field in required_fields):
            return False
        
        if output["input_type"] not in ["image", "text_report"]:
            return False
        
        return True


# Example usage
if __name__ == "__main__":
    handler = InputHandler()
    
    # Test with synthetic text report
    sample_report = """
    LUMBAR SPINE MRI WITHOUT CONTRAST
    
    L4-L5: Moderate disc desiccation. Moderate left neural foraminal narrowing 
    due to facet hypertrophy and uncovertebral spurring. Central canal measures 
    10mm (mild stenosis).
    
    L5-S1: Mild disc height loss. No significant stenosis.
    """
    
    result = handler.process(sample_report)
    print(json.dumps(result, indent=2))
