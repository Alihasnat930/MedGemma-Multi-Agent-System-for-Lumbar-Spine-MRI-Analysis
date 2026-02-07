"""
Integration Bridge for MedGemma Agentic Workflow
Connects the legacy CNN system with the new multi-agent reasoning system
"""

from typing import Dict, Any, Optional
import sys
from pathlib import Path

# Add agents to path
agents_path = Path(__file__).parent / "agents"
if str(agents_path) not in sys.path:
    sys.path.insert(0, str(agents_path))

# Lazy imports - only import when orchestrator is actually created
# This avoids slow transformers import at startup


class MedGemmaBridge:
    """
    Bridge between legacy CNN classification system and MedGemma agentic workflow.
    Allows both systems to work together or independently.
    """
    
    def __init__(self):
        """Initialize the bridge (orchestrator created on first use)."""
        self._orchestrator = None
    
    @property
    def orchestrator(self):
        """Lazy-load orchestrator only when needed."""
        if self._orchestrator is None:
            # Import here to avoid slow startup  
            from agents.agent_orchestrator import AgentOrchestrator
            self._orchestrator = AgentOrchestrator(verbose=False, strict_validation=False)
        return self._orchestrator
    
    def analyze_with_agents(self, input_data: str) -> Dict[str, Any]:
        """
        Analyze MRI data using the agentic workflow.
        
        Args:
            input_data: MRI report text or file path
            
        Returns:
            Complete workflow results
        """
        try:
            results = self.orchestrator.process(input_data)
            return results
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def convert_cnn_to_report_text(self, predictions: Dict[str, Any], 
                                    image_metadata: Optional[Dict] = None) -> str:
        """
        Convert CNN predictions to MRI report text format for agent processing.
        
        Args:
            predictions: Dictionary with CNN model predictions
            image_metadata: Optional metadata about the MRI image
            
        Returns:
            Formatted MRI report text
        """
        report_lines = [
            "LUMBAR SPINE MRI - AI ANALYSIS",
            "",
            "TECHNIQUE: Multi-view MRI imaging analyzed by CNN model.",
            "",
            "FINDINGS:",
            ""
        ]
        
        # Map CNN predictions to clinical descriptions
        level_findings = self._group_findings_by_level(predictions)
        
        for level, findings in level_findings.items():
            report_lines.append(f"{level}:")
            for finding in findings:
                severity = finding['severity']
                finding_type = finding['type']
                description = self._get_clinical_description(finding_type, severity)
                report_lines.append(f"  {description}")
            report_lines.append("")
        
        if image_metadata:
            report_lines.append("Additional observations:")
            report_lines.append(f"  Image quality: {image_metadata.get('quality', 'Good')}")
            report_lines.append("")
        
        return "\n".join(report_lines)
    
    def _group_findings_by_level(self, predictions: Dict[str, Any]) -> Dict[str, list]:
        """Group predictions by spinal level."""
        # Assume predictions have format: {finding_type: severity_label}
        # Example: {"left_neural_foraminal_narrowing": "Moderate"}
        
        levels = {
            'L1-L2': [],
            'L2-L3': [],
            'L3-L4': [],
            'L4-L5': [],
            'L5-S1': []
        }
        
        # For this integration, we'll distribute findings across levels
        # In production, the CNN model would predict per-level
        level_list = list(levels.keys())
        
        for i, (finding_type, severity) in enumerate(predictions.items()):
            if severity != "Normal/Mild" or "stenosis" in finding_type:
                # Rotate through levels for demonstration
                level = level_list[i % len(level_list)]
                levels[level].append({
                    'type': finding_type,
                    'severity': severity
                })
        
        # Remove empty levels
        return {k: v for k, v in levels.items() if v}
    
    def _get_clinical_description(self, finding_type: str, severity: str) -> str:
        """Convert finding type and severity to clinical description."""
        descriptions = {
            "left_neural_foraminal_narrowing": {
                "Normal/Mild": "Left neural foramen patent",
                "Moderate": "Moderate left neural foraminal narrowing",
                "Severe": "Severe left neural foraminal stenosis"
            },
            "right_neural_foraminal_narrowing": {
                "Normal/Mild": "Right neural foramen patent",
                "Moderate": "Moderate right neural foraminal narrowing",
                "Severe": "Severe right neural foraminal stenosis"
            },
            "left_subarticular_stenosis": {
                "Normal/Mild": "Left lateral recess normal",
                "Moderate": "Moderate left subarticular stenosis",
                "Severe": "Severe left subarticular stenosis"
            },
            "right_subarticular_stenosis": {
                "Normal/Mild": "Right lateral recess normal",
                "Moderate": "Moderate right subarticular stenosis",
                "Severe": "Severe right subarticular stenosis"
            },
            "spinal_canal_stenosis": {
                "Normal/Mild": "Central canal normal caliber",
                "Moderate": "Moderate central canal stenosis",
                "Severe": "Severe central canal stenosis"
            }
        }
        
        return descriptions.get(finding_type, {}).get(
            severity,
            f"{severity} {finding_type.replace('_', ' ')}"
        )
    
    def hybrid_analysis(self, image_path: str, cnn_predictions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Perform hybrid analysis combining CNN and agentic workflow.
        
        Args:
            image_path: Path to MRI image
            cnn_predictions: Predictions from CNN model
            
        Returns:
            Combined analysis results
        """
        # Convert CNN predictions to report text
        report_text = self.convert_cnn_to_report_text(cnn_predictions)
        
        # Run agentic workflow on the generated report
        agent_results = self.analyze_with_agents(report_text)
        
        return {
            "mode": "hybrid",
            "cnn_predictions": cnn_predictions,
            "synthetic_report": report_text,
            "agent_analysis": agent_results,
            "success": agent_results.get("success", False)
        }
    
    def get_enhanced_report(self, results: Dict[str, Any]) -> str:
        """
        Extract formatted report from agent results.
        
        Args:
            results: Full workflow results from agents
            
        Returns:
            Formatted text report
        """
        if not results.get("success"):
            return f"Analysis failed: {results.get('error', 'Unknown error')}"
        
        workflow_results = results.get("workflow_results", {})
        report_data = workflow_results.get("step5_report_generation", {})
        
        return report_data.get("formatted_report", "Report generation failed")
    
    def get_safety_summary(self, results: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract safety validation summary.
        
        Args:
            results: Full workflow results
            
        Returns:
            Safety summary dictionary
        """
        if not results.get("success"):
            return {"safe": False, "error": results.get("error")}
        
        workflow_results = results.get("workflow_results", {})
        validation = workflow_results.get("step4_safety_validation", {})
        
        return {
            "safe": validation.get("validation_passed", False),
            "safety_score": validation.get("overall_safety_score", 0.0),
            "issues_count": len(validation.get("issues_detected", [])),
            "red_flags_count": len(validation.get("red_flags", [])),
            "human_review_required": validation.get("human_review_required", False),
            "summary": validation.get("validation_summary", "")
        }


# Global instance for use in FastAPI
medgemma_bridge = MedGemmaBridge()


# Helper functions for backward compatibility
def analyze_report_text(report_text: str) -> Dict[str, Any]:
    """Analyze a text report using agents."""
    return medgemma_bridge.analyze_with_agents(report_text)


def analyze_with_cnn_integration(cnn_predictions: Dict[str, Any]) -> Dict[str, Any]:
    """Analyze CNN predictions with agent enhancement."""
    report_text = medgemma_bridge.convert_cnn_to_report_text(cnn_predictions)
    return medgemma_bridge.analyze_with_agents(report_text)
