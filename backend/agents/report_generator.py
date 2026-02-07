"""
Report Generator Module
Generates structured clinical reports from validated findings
"""

from typing import Dict, Any, List
from datetime import datetime


class ReportGenerator:
    """
    Agent 5: Clinical Report Generator
    Creates professional radiology-style reports with findings and recommendations.
    """
    
    def __init__(self, include_technical_details: bool = True):
        """
        Initialize report generator.
        
        Args:
            include_technical_details: Include confidence scores and metadata
        """
        self.include_technical_details = include_technical_details
    
    def process(self, features: Dict[str, Any], reasoning: Dict[str, Any], 
                validation: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate clinical report from all agent outputs.
        
        Args:
            features: Extracted features
            reasoning: Clinical reasoning results
            validation: Safety validation results
            
        Returns:
            Structured report dictionary
        """
        report = {
            "report_header": self._generate_header(),
            "findings_section": self._generate_findings_section(features, reasoning),
            "impression_section": self._generate_impression_section(reasoning),
            "recommendations_section": self._generate_recommendations_section(reasoning, validation),
            "safety_notes": self._generate_safety_section(validation),
            "metadata": self._generate_metadata(features, reasoning, validation)
        }
        
        # Generate formatted text report
        report["formatted_report"] = self._format_full_report(report)
        
        return report
    
    def _generate_header(self) -> Dict[str, str]:
        """Generate report header."""
        return {
            "report_title": "LUMBAR SPINE MRI REPORT",
            "report_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "report_type": "AI-Assisted Analysis (MedGemma Agentic Workflow)",
            "clinical_history": "AI-based analysis of lumbar spine imaging for degenerative changes"
        }
    
    def _generate_findings_section(self, features: Dict[str, Any], 
                                   reasoning: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate detailed findings organized by spinal level."""
        findings = features.get("findings", [])
        assessments = reasoning.get("severity_assessments", [])
        
        # Create assessment lookup
        assessment_map = {a["finding_id"]: a for a in assessments}
        
        # Organize findings by level
        level_findings = {}
        for finding in findings:
            level = finding.get("level", "Unknown")
            if level not in level_findings:
                level_findings[level] = []
            
            # Combine finding with assessment
            assessment = assessment_map.get(finding.get("id"), {})
            
            combined = {
                "finding_id": finding.get("id"),
                "level": level,
                "type": finding.get("type", "").replace('_', ' ').title(),
                "side": finding.get("side", "").capitalize(),
                "description": finding.get("description"),
                "severity": assessment.get("severity_grade", "Ungraded"),
                "clinical_reasoning": assessment.get("clinical_reasoning", ""),
                "confidence": finding.get("confidence", 0.0) if self.include_technical_details else None
            }
            level_findings[level].append(combined)
        
        # Sort by spinal level
        level_order = ['L1-L2', 'L2-L3', 'L3-L4', 'L4-L5', 'L5-S1', 'multiple', 'Unknown']
        sorted_findings = []
        
        for level in level_order:
            if level in level_findings:
                sorted_findings.extend(level_findings[level])
        
        return sorted_findings
    
    def _generate_impression_section(self, reasoning: Dict[str, Any]) -> Dict[str, Any]:
        """Generate impression (summary) section."""
        overall = reasoning.get("overall_assessment", {})
        assessments = reasoning.get("severity_assessments", [])
        
        # Create numbered impression points
        impression_points = []
        
        # Add dominant pathology
        if overall.get("dominant_pathology"):
            impression_points.append(overall.get("summary", "Degenerative findings present"))
        
        # Add significant findings
        for assessment in assessments:
            if assessment.get("clinical_significance") in ["High", "Moderate"]:
                point = f"{assessment.get('severity_grade')} {assessment.get('finding_id')} "
                point += f"with {assessment.get('clinical_significance').lower()} clinical significance"
                impression_points.append(point)
        
        # Add negative findings
        if all(a.get("severity_grade") == "Mild" for a in assessments):
            impression_points.append("No acute fracture, mass lesion, or high-grade stenosis")
        
        return {
            "summary": overall.get("summary"),
            "key_points": impression_points[:5],  # Limit to 5 key points
            "urgency_level": overall.get("urgency", "routine")
        }
    
    def _generate_recommendations_section(self, reasoning: Dict[str, Any], 
                                         validation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate recommendations section."""
        overall = reasoning.get("overall_assessment", {})
        
        recommendations = [
            "Clinical correlation with patient symptoms is strongly recommended"
        ]
        
        # Add management recommendations
        mgmt_recs = overall.get("management_recommendations", [])
        recommendations.extend(mgmt_recs)
        
        # Add follow-up based on urgency
        urgency = overall.get("urgency", "routine")
        if urgency == "urgent":
            recommendations.append("Urgent clinical evaluation and specialist consultation recommended")
        elif urgency == "semi_urgent":
            recommendations.append("Follow-up with spine specialist within 2-4 weeks")
        elif urgency == "routine_referral":
            recommendations.append("Consider referral to spine specialist if symptoms persist")
        else:
            recommendations.append("Routine follow-up as clinically indicated")
        
        # Add safety-related recommendations
        if not validation.get("safe_to_report", True):
            recommendations.append("IMPORTANT: This AI-generated report requires radiologist review before clinical use")
        
        return {
            "recommendations": recommendations,
            "follow_up_timing": self._get_follow_up_timing(urgency)
        }
    
    def _generate_safety_section(self, validation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate safety and disclaimer section."""
        safety_section = {
            "validation_passed": validation.get("validation_passed", False),
            "safety_score": validation.get("overall_safety_score", 0.0),
            "issues_count": len(validation.get("issues_detected", [])),
            "red_flags_count": len(validation.get("red_flags", [])),
            "human_review_required": validation.get("human_review_required", False),
            "disclaimer": self._generate_disclaimer()
        }
        
        # Add specific safety warnings if needed
        if validation.get("red_flags"):
            safety_section["urgent_warnings"] = [
                rf["finding"] for rf in validation["red_flags"]
            ]
        
        return safety_section
    
    def _generate_disclaimer(self) -> str:
        """Generate medical disclaimer."""
        return (
            "DISCLAIMER: This report was generated using AI-assisted analysis as a demonstration "
            "of agentic medical workflow. It is not intended for clinical use without review by "
            "a qualified radiologist. All findings should be correlated with clinical presentation "
            "and confirmed by a licensed medical professional. This is a synthetic demonstration "
            "for the MedGemma Impact Challenge."
        )
    
    def _generate_metadata(self, features: Dict[str, Any], reasoning: Dict[str, Any], 
                          validation: Dict[str, Any]) -> Dict[str, Any]:
        """Generate report metadata."""
        return {
            "total_findings": len(features.get("findings", [])),
            "findings_by_severity": self._count_by_severity(reasoning),
            "overall_urgency": reasoning.get("overall_assessment", {}).get("urgency"),
            "safety_validated": validation.get("validation_passed", False),
            "confidence_range": self._get_confidence_range(features),
            "processing_pipeline": [
                "Input Handler",
                "Feature Extractor",
                "MedGemma Reasoner",
                "Safety Validator",
                "Report Generator"
            ]
        }
    
    def _count_by_severity(self, reasoning: Dict[str, Any]) -> Dict[str, int]:
        """Count findings by severity grade."""
        assessments = reasoning.get("severity_assessments", [])
        counts = {"Severe": 0, "Moderate": 0, "Mild": 0}
        
        for assessment in assessments:
            grade = assessment.get("severity_grade", "Mild")
            if grade in counts:
                counts[grade] += 1
        
        return counts
    
    def _get_confidence_range(self, features: Dict[str, Any]) -> Dict[str, float]:
        """Get min/max confidence scores."""
        findings = features.get("findings", [])
        confidences = [f.get("confidence", 0.0) for f in findings]
        
        if not confidences:
            return {"min": 0.0, "max": 0.0}
        
        return {
            "min": min(confidences),
            "max": max(confidences),
            "mean": sum(confidences) / len(confidences)
        }
    
    def _get_follow_up_timing(self, urgency: str) -> str:
        """Get recommended follow-up timing."""
        timing_map = {
            "urgent": "Within 24-48 hours",
            "semi_urgent": "Within 1-2 weeks",
            "routine_referral": "Within 4-6 weeks",
            "routine": "As clinically indicated (3-6 months)"
        }
        return timing_map.get(urgency, "As clinically indicated")
    
    def _format_full_report(self, report: Dict[str, Any]) -> str:
        """Format complete report as readable text."""
        lines = []
        
        # Header
        header = report["report_header"]
        lines.append("=" * 80)
        lines.append(header["report_title"].center(80))
        lines.append("=" * 80)
        lines.append(f"Report Date: {header['report_date']}")
        lines.append(f"Report Type: {header['report_type']}")
        lines.append("")
        lines.append(f"CLINICAL HISTORY: {header['clinical_history']}")
        lines.append("")
        
        # Findings
        lines.append("FINDINGS:")
        lines.append("-" * 80)
        findings = report["findings_section"]
        
        current_level = None
        for finding in findings:
            if finding["level"] != current_level:
                current_level = finding["level"]
                lines.append(f"\n{current_level}:")
            
            finding_text = f"  • {finding['type']} ({finding['side']}): {finding['description']}"
            lines.append(finding_text)
            lines.append(f"    Severity: {finding['severity']}")
            if finding.get('clinical_reasoning'):
                lines.append(f"    Clinical Note: {finding['clinical_reasoning']}")
            if self.include_technical_details and finding.get('confidence'):
                lines.append(f"    Confidence: {finding['confidence']:.2f}")
        
        lines.append("")
        
        # Impression
        impression = report["impression_section"]
        lines.append("IMPRESSION:")
        lines.append("-" * 80)
        for i, point in enumerate(impression["key_points"], 1):
            lines.append(f"{i}. {point}")
        lines.append(f"\nOverall Assessment: {impression['summary']}")
        lines.append(f"Urgency Level: {impression['urgency_level'].upper()}")
        lines.append("")
        
        # Recommendations
        recs = report["recommendations_section"]
        lines.append("RECOMMENDATIONS:")
        lines.append("-" * 80)
        for rec in recs["recommendations"]:
            lines.append(f"• {rec}")
        lines.append(f"\nRecommended Follow-up: {recs['follow_up_timing']}")
        lines.append("")
        
        # Safety notes
        safety = report["safety_notes"]
        if safety.get("urgent_warnings"):
            lines.append("⚠ URGENT WARNINGS:")
            lines.append("-" * 80)
            for warning in safety["urgent_warnings"]:
                lines.append(f"! {warning}")
            lines.append("")
        
        if safety.get("human_review_required"):
            lines.append("⚠ HUMAN REVIEW REQUIRED")
            lines.append("")
        
        # Disclaimer
        lines.append("DISCLAIMER:")
        lines.append("-" * 80)
        lines.append(safety["disclaimer"])
        lines.append("")
        
        # Metadata (if technical details enabled)
        if self.include_technical_details:
            meta = report["metadata"]
            lines.append("REPORT METADATA:")
            lines.append("-" * 80)
            lines.append(f"Total Findings: {meta['total_findings']}")
            lines.append(f"Severity Distribution: {meta['findings_by_severity']}")
            lines.append(f"Confidence Range: {meta['confidence_range']['min']:.2f} - {meta['confidence_range']['max']:.2f}")
            lines.append(f"Processing Pipeline: {' → '.join(meta['processing_pipeline'])}")
        
        lines.append("=" * 80)
        
        return "\n".join(lines)


# Example usage
if __name__ == "__main__":
    import json
    
    generator = ReportGenerator()
    
    sample_features = {
        "findings": [{
            "id": "finding_001",
            "level": "L4-L5",
            "side": "left",
            "type": "neural_foraminal_narrowing",
            "description": "Moderate narrowing",
            "confidence": 0.87
        }]
    }
    
    sample_reasoning = {
        "severity_assessments": [{
            "finding_id": "finding_001",
            "severity_grade": "Moderate",
            "severity_score": 3,
            "clinical_reasoning": "May cause L5 radiculopathy",
            "clinical_significance": "Moderate",
            "urgency": "routine_referral"
        }],
        "overall_assessment": {
            "summary": "Moderate degenerative changes",
            "urgency": "routine_referral"
        }
    }
    
    sample_validation = {
        "validation_passed": True,
        "overall_safety_score": 0.95,
        "issues_detected": [],
        "red_flags": [],
        "human_review_required": False
    }
    
    report = generator.process(sample_features, sample_reasoning, sample_validation)
    print(report["formatted_report"])
