"""
Safety Validator Module
Validates medical reasoning outputs for consistency and safety
"""

from typing import Dict, Any, List, Tuple


class SafetyValidator:
    """
    Agent 4: Safety and Consistency Validator
    Checks for anatomical errors, logical inconsistencies, and hallucinations.
    """
    
    VALID_LEVELS = ['L1-L2', 'L2-L3', 'L3-L4', 'L4-L5', 'L5-S1']
    VALID_SIDES = ['left', 'right', 'bilateral', 'central']
    RED_FLAG_KEYWORDS = ['tumor', 'mass', 'infection', 'fracture', 'cauda equina']
    
    MIN_CONFIDENCE_THRESHOLD = 0.6
    MAX_SEVERITY_SCORE = 5
    
    def __init__(self, strict_mode: bool = False):
        """
        Initialize safety validator.
        
        Args:
            strict_mode: If True, applies stricter validation rules
        """
        self.strict_mode = strict_mode
        self.issues: List[Dict[str, Any]] = []
        self.red_flags: List[Dict[str, Any]] = []
    
    def process(self, features: Dict[str, Any], reasoning: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate features and reasoning for safety.
        
        Args:
            features: Output from FeatureExtractor
            reasoning: Output from MedGemmaReasoner
            
        Returns:
            Validation report with flags and safety status
        """
        self.issues = []
        self.red_flags = []
        
        # Run validation checks
        self._validate_anatomical_correctness(features)
        self._validate_logical_consistency(features, reasoning)
        self._validate_confidence_scores(features)
        self._check_for_contradictions(reasoning)
        self._detect_red_flags(features, reasoning)
        self._validate_severity_scores(reasoning)
        
        # Determine if human review is needed
        human_review_required = self._determine_human_review_needed()
        
        # Calculate overall safety score
        safety_score = self._calculate_safety_score()
        
        return {
            "validation_passed": len([i for i in self.issues if i['severity'] == 'critical']) == 0,
            "overall_safety_score": safety_score,
            "issues_detected": self.issues,
            "red_flags": self.red_flags,
            "human_review_required": human_review_required,
            "safe_to_report": safety_score >= 0.7 and not human_review_required,
            "validation_summary": self._generate_summary()
        }
    
    def _validate_anatomical_correctness(self, features: Dict[str, Any]) -> None:
        """Check for anatomically impossible findings."""
        findings = features.get("findings", [])
        
        for finding in findings:
            level = finding.get("level", "")
            side = finding.get("side", "")
            
            # Check for invalid spinal levels
            if level and level not in self.VALID_LEVELS and level != "multiple":
                self.issues.append({
                    "severity": "critical",
                    "category": "anatomical",
                    "finding_id": finding.get("id"),
                    "issue": f"Invalid spinal level: {level}. Only L1-L2 through L5-S1 are valid.",
                    "recommendation": "Correct the spinal level or flag for human review"
                })
            
            # Check for invalid laterality
            if side and side not in self.VALID_SIDES:
                self.issues.append({
                    "severity": "minor",
                    "category": "anatomical",
                    "finding_id": finding.get("id"),
                    "issue": f"Unusual side specification: {side}",
                    "recommendation": "Verify laterality"
                })
    
    def _validate_logical_consistency(self, features: Dict[str, Any], 
                                     reasoning: Dict[str, Any]) -> None:
        """Check for logical contradictions."""
        findings = features.get("findings", [])
        assessments = reasoning.get("severity_assessments", [])
        
        # Check if number of findings matches assessments
        if len(findings) != len(assessments):
            self.issues.append({
                "severity": "major",
                "category": "logical",
                "finding_id": None,
                "issue": f"Mismatch: {len(findings)} findings but {len(assessments)} assessments",
                "recommendation": "Ensure all findings are assessed"
            })
        
        # Check for contradictory severity grades
        for assessment in assessments:
            grade = assessment.get("severity_grade", "")
            score = assessment.get("severity_score", 0)
            
            # Severe grade should have high score
            if grade == "Severe" and score < 3:
                self.issues.append({
                    "severity": "major",
                    "category": "logical",
                    "finding_id": assessment.get("finding_id"),
                    "issue": f"Severity grade '{grade}' inconsistent with score {score}",
                    "recommendation": "Realign severity grade with score"
                })
            
            # Mild grade should have low score
            if grade == "Mild" and score > 2:
                self.issues.append({
                    "severity": "minor",
                    "category": "logical",
                    "finding_id": assessment.get("finding_id"),
                    "issue": f"Severity grade '{grade}' may be understated (score {score})",
                    "recommendation": "Review severity classification"
                })
    
    def _validate_confidence_scores(self, features: Dict[str, Any]) -> None:
        """Check confidence scores and flag low confidence findings."""
        findings = features.get("findings", [])
        
        for finding in findings:
            confidence = finding.get("confidence", 0.0)
            
            # Check for invalid confidence range
            if confidence < 0 or confidence > 1:
                self.issues.append({
                    "severity": "critical",
                    "category": "confidence",
                    "finding_id": finding.get("id"),
                    "issue": f"Invalid confidence score: {confidence}. Must be between 0 and 1.",
                    "recommendation": "Correct confidence score"
                })
            
            # Flag low confidence
            elif confidence < self.MIN_CONFIDENCE_THRESHOLD:
                self.issues.append({
                    "severity": "minor",
                    "category": "confidence",
                    "finding_id": finding.get("id"),
                    "issue": f"Low confidence ({confidence:.2f}) - recommend radiologist review",
                    "recommendation": "Human verification advised"
                })
    
    def _check_for_contradictions(self, reasoning: Dict[str, Any]) -> None:
        """Check for contradictions in reasoning."""
        assessments = reasoning.get("severity_assessments", [])
        
        # Check for multiple conflicting urgency levels
        urgencies = [a.get("urgency") for a in assessments]
        
        if "urgent" in urgencies and "routine" in urgencies:
            self.issues.append({
                "severity": "minor",
                "category": "logical",
                "finding_id": None,
                "issue": "Mixed urgency levels detected (urgent and routine)",
                "recommendation": "Review urgency classification for consistency"
            })
    
    def _detect_red_flags(self, features: Dict[str, Any], reasoning: Dict[str, Any]) -> None:
        """Detect urgent/emergent findings requiring immediate attention."""
        findings = features.get("findings", [])
        assessments = reasoning.get("severity_assessments", [])
        
        # Check for red flag keywords in descriptions
        for finding in findings:
            description = finding.get("description", "").lower()
            for keyword in self.RED_FLAG_KEYWORDS:
                if keyword in description:
                    self.red_flags.append({
                        "type": "emergent",
                        "finding": f"Potential {keyword} detected: {finding.get('description')}",
                        "action_required": "Immediate radiologist review required",
                        "finding_id": finding.get("id")
                    })
        
        # Check for severe findings with urgent classification
        for assessment in assessments:
            if assessment.get("severity_grade") == "Severe" and assessment.get("urgency") == "urgent":
                self.red_flags.append({
                    "type": "urgent",
                    "finding": assessment.get("clinical_reasoning"),
                    "action_required": "Urgent clinical evaluation recommended",
                    "finding_id": assessment.get("finding_id")
                })
    
    def _validate_severity_scores(self, reasoning: Dict[str, Any]) -> None:
        """Validate severity scores are within acceptable range."""
        assessments = reasoning.get("severity_assessments", [])
        
        for assessment in assessments:
            score = assessment.get("severity_score", 0)
            
            if score > self.MAX_SEVERITY_SCORE:
                self.issues.append({
                    "severity": "major",
                    "category": "grading",
                    "finding_id": assessment.get("finding_id"),
                    "issue": f"Severity score {score} exceeds maximum {self.MAX_SEVERITY_SCORE}",
                    "recommendation": "Cap severity score at maximum value"
                })
    
    def _determine_human_review_needed(self) -> bool:
        """Determine if human review is required."""
        # Critical issues always require review
        if any(i['severity'] == 'critical' for i in self.issues):
            return True
        
        # Red flags require review
        if self.red_flags:
            return True
        
        # Multiple major issues require review
        if sum(1 for i in self.issues if i['severity'] == 'major') >= 2:
            return True
        
        # Strict mode requires review for any issues
        if self.strict_mode and self.issues:
            return True
        
        return False
    
    def _calculate_safety_score(self) -> float:
        """Calculate overall safety score (0-1)."""
        base_score = 1.0
        
        # Deduct for issues
        for issue in self.issues:
            if issue['severity'] == 'critical':
                base_score -= 0.3
            elif issue['severity'] == 'major':
                base_score -= 0.15
            elif issue['severity'] == 'minor':
                base_score -= 0.05
        
        # Deduct for red flags
        base_score -= len(self.red_flags) * 0.1
        
        return max(0.0, base_score)
    
    def _generate_summary(self) -> str:
        """Generate human-readable validation summary."""
        if not self.issues and not self.red_flags:
            return "All validation checks passed. No safety concerns identified."
        
        summary_parts = []
        
        if self.issues:
            critical_count = sum(1 for i in self.issues if i['severity'] == 'critical')
            major_count = sum(1 for i in self.issues if i['severity'] == 'major')
            minor_count = sum(1 for i in self.issues if i['severity'] == 'minor')
            
            issue_summary = f"Detected {len(self.issues)} issue(s): "
            counts = []
            if critical_count:
                counts.append(f"{critical_count} critical")
            if major_count:
                counts.append(f"{major_count} major")
            if minor_count:
                counts.append(f"{minor_count} minor")
            issue_summary += ", ".join(counts)
            summary_parts.append(issue_summary)
        
        if self.red_flags:
            summary_parts.append(f"{len(self.red_flags)} red flag(s) requiring immediate attention")
        
        return ". ".join(summary_parts) + "."


# Example usage
if __name__ == "__main__":
    import json
    
    validator = SafetyValidator()
    
    sample_features = {
        "findings": [{
            "id": "finding_001",
            "level": "L4-L5",
            "side": "left",
            "confidence": 0.87,
            "description": "Moderate stenosis"
        }]
    }
    
    sample_reasoning = {
        "severity_assessments": [{
            "finding_id": "finding_001",
            "severity_grade": "Moderate",
            "severity_score": 3,
            "urgency": "routine_referral"
        }]
    }
    
    result = validator.process(sample_features, sample_reasoning)
    print(json.dumps(result, indent=2))
