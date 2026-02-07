"""
Agent Orchestrator
Coordinates the execution of all agents in the medical workflow pipeline
"""

from typing import Dict, Any, Optional
import json
import time
from datetime import datetime

from .input_handler import InputHandler
from .feature_extractor import FeatureExtractor
from .medgemma_reasoner import MedGemmaReasoner
from .safety_validator import SafetyValidator
from .report_generator import ReportGenerator


class AgentOrchestrator:
    """
    Orchestrates the complete agentic workflow for lumbar spine MRI analysis.
    
    Pipeline:
    1. Input Handler - Validate and parse input
    2. Feature Extractor - Extract medical features
    3. MedGemma Reasoner - Perform clinical reasoning
    4. Safety Validator - Check for errors and inconsistencies
    5. Report Generator - Create structured clinical report
    """
    
    def __init__(self, verbose: bool = True, strict_validation: bool = False):
        """
        Initialize the orchestrator and all agents.
        
        Args:
            verbose: Print detailed progress logs
            strict_validation: Use strict mode in safety validation
        """
        self.verbose = verbose
        self.execution_log = []
        
        # Initialize all agents
        self.input_handler = InputHandler()
        self.feature_extractor = FeatureExtractor()
        self.medgemma_reasoner = MedGemmaReasoner()  # use_real_api read from config
        self.safety_validator = SafetyValidator(strict_mode=strict_validation)
        self.report_generator = ReportGenerator(include_technical_details=True)
        
        self._log("Orchestrator initialized with all agents")
    
    def process(self, input_data: str) -> Dict[str, Any]:
        """
        Execute the complete agentic workflow.
        
        Args:
            input_data: Either file path to MRI image/report or text content
            
        Returns:
            Complete workflow results including final report and all intermediate outputs
        """
        workflow_start = time.time()
        self._log("=" * 80)
        self._log("STARTING AGENTIC WORKFLOW")
        self._log("=" * 80)
        
        try:
            # Step 1: Input Handling
            step1_result = self._execute_step(
                step_name="1. Input Handler",
                agent=self.input_handler,
                input_data=input_data
            )
            
            # Step 2: Feature Extraction
            step2_result = self._execute_step(
                step_name="2. Feature Extractor",
                agent=self.feature_extractor,
                input_data=step1_result
            )
            
            # Step 3: Clinical Reasoning (MedGemma)
            step3_result = self._execute_step(
                step_name="3. MedGemma Clinical Reasoner",
                agent=self.medgemma_reasoner,
                input_data=step2_result
            )
            
            # Step 4: Safety Validation
            step4_result = self._execute_step(
                step_name="4. Safety Validator",
                agent=self.safety_validator,
                input_data=(step2_result, step3_result)
            )
            
            # Step 5: Report Generation
            step5_result = self._execute_step(
                step_name="5. Report Generator",
                agent=self.report_generator,
                input_data=(step2_result, step3_result, step4_result)
            )
            
            workflow_end = time.time()
            total_time = workflow_end - workflow_start
            
            self._log("=" * 80)
            self._log(f"WORKFLOW COMPLETED SUCCESSFULLY in {total_time:.2f} seconds")
            self._log("=" * 80)
            
            # Compile complete results
            return {
                "success": True,
                "workflow_results": {
                    "step1_input_handling": step1_result,
                    "step2_feature_extraction": step2_result,
                    "step3_clinical_reasoning": step3_result,
                    "step4_safety_validation": step4_result,
                    "step5_report_generation": step5_result
                },
                "final_report": step5_result,
                "execution_metadata": {
                    "total_time_seconds": round(total_time, 2),
                    "timestamp": datetime.now().isoformat(),
                    "agents_executed": 5,
                    "execution_log": self.execution_log
                }
            }
            
        except Exception as e:
            self._log(f"ERROR: Workflow failed - {str(e)}", level="ERROR")
            return {
                "success": False,
                "error": str(e),
                "execution_log": self.execution_log
            }
    
    def _execute_step(self, step_name: str, agent: Any, input_data: Any) -> Dict[str, Any]:
        """
        Execute a single agent step with timing and error handling.
        
        Args:
            step_name: Human-readable name of the step
            agent: Agent instance to execute
            input_data: Input for the agent
            
        Returns:
            Agent output
        """
        self._log(f"\n{step_name}")
        self._log("-" * 80)
        
        step_start = time.time()
        
        try:
            # Handle multiple inputs for certain agents
            if isinstance(input_data, tuple):
                result = agent.process(*input_data)
            else:
                result = agent.process(input_data)
            
            step_end = time.time()
            step_time = step_end - step_start
            
            # Log success
            self._log(f"✓ Completed in {step_time:.3f}s", level="SUCCESS")
            
            # Log key metrics
            self._log_step_summary(step_name, result)
            
            return result
            
        except Exception as e:
            step_end = time.time()
            self._log(f"✗ Failed: {str(e)}", level="ERROR")
            raise RuntimeError(f"{step_name} failed: {str(e)}")
    
    def _log_step_summary(self, step_name: str, result: Dict[str, Any]) -> None:
        """Log summary information for each step."""
        if "1. Input" in step_name:
            self._log(f"  Input Type: {result.get('input_type')}")
            self._log(f"  Format: {result.get('format')}")
        
        elif "2. Feature" in step_name:
            findings_count = len(result.get('findings', []))
            self._log(f"  Findings Extracted: {findings_count}")
            if findings_count > 0:
                self._log(f"  Extraction Method: {result.get('metadata', {}).get('extraction_method')}")
        
        elif "3. MedGemma" in step_name:
            assessments = result.get('severity_assessments', [])
            self._log(f"  Assessments Generated: {len(assessments)}")
            if assessments:
                urgency = result.get('overall_assessment', {}).get('urgency', 'N/A')
                self._log(f"  Overall Urgency: {urgency}")
        
        elif "4. Safety" in step_name:
            validation_passed = result.get('validation_passed', False)
            safety_score = result.get('overall_safety_score', 0)
            issues_count = len(result.get('issues_detected', []))
            self._log(f"  Validation: {'PASSED' if validation_passed else 'FAILED'}")
            self._log(f"  Safety Score: {safety_score:.2f}")
            self._log(f"  Issues Detected: {issues_count}")
            if result.get('red_flags'):
                self._log(f"  ⚠ Red Flags: {len(result['red_flags'])}", level="WARNING")
        
        elif "5. Report" in step_name:
            findings_count = result.get('metadata', {}).get('total_findings', 0)
            self._log(f"  Report Generated: {findings_count} findings documented")
            severity_dist = result.get('metadata', {}).get('findings_by_severity', {})
            self._log(f"  Severity Distribution: {severity_dist}")
    
    def _log(self, message: str, level: str = "INFO") -> None:
        """
        Log a message if verbose mode is enabled.
        
        Args:
            message: Log message
            level: Log level (INFO, SUCCESS, WARNING, ERROR)
        """
        timestamp = datetime.now().strftime("%H:%M:%S.%f")[:-3]
        log_entry = {
            "timestamp": timestamp,
            "level": level,
            "message": message
        }
        self.execution_log.append(log_entry)
        
        if self.verbose:
            # Color-code by level (basic terminal colors)
            level_prefix = {
                "INFO": "",
                "SUCCESS": "✓ ",
                "WARNING": "⚠ ",
                "ERROR": "✗ "
            }.get(level, "")
            
            print(f"{level_prefix}{message}")
    
    def get_execution_log(self) -> list:
        """Return the complete execution log."""
        return self.execution_log
    
    def save_results(self, results: Dict[str, Any], output_path: str) -> None:
        """
        Save workflow results to file.
        
        Args:
            results: Workflow results dictionary
            output_path: File path to save results
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2)
        
        self._log(f"Results saved to {output_path}")
    
    def print_final_report(self, results: Dict[str, Any]) -> None:
        """
        Print the final formatted report.
        
        Args:
            results: Complete workflow results
        """
        if results.get('success'):
            report = results['workflow_results']['step5_report_generation']
            print("\n\n")
            print(report.get('formatted_report', 'Report not available'))
        else:
            print(f"\nWorkflow failed: {results.get('error')}")


# Example usage
if __name__ == "__main__":
    # Initialize orchestrator
    orchestrator = AgentOrchestrator(verbose=True, strict_validation=False)
    
    # Sample synthetic report
    sample_input = """
    LUMBAR SPINE MRI WITHOUT CONTRAST
    
    L3-L4: Mild disc desiccation. No significant stenosis.
    
    L4-L5: Moderate disc desiccation. Moderate left neural foraminal narrowing 
    due to facet hypertrophy and uncovertebral spurring. Central canal measures 
    10mm (mild stenosis). Right foramen patent.
    
    L5-S1: Mild disc height loss. Mild bilateral facet arthropathy. 
    No significant stenosis.
    
    Vertebral alignment: Normal. No spondylolisthesis.
    """
    
    # Execute workflow
    results = orchestrator.process(sample_input)
    
    # Print final report
    orchestrator.print_final_report(results)
    
    # Optionally save results
    # orchestrator.save_results(results, "workflow_results.json")
