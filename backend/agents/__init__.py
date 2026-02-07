"""
MedGemma Agentic Workflow for Lumbar Spine MRI Analysis

A multi-agent system demonstrating step-by-step medical reasoning
using MedGemma for clinical interpretation.

Agents:
- InputHandler: Validates and structures input data
- FeatureExtractor: Extracts medical features from MRI reports
- MedGemmaReasoner: Performs clinical reasoning and severity assessment
- SafetyValidator: Validates outputs for safety and consistency
- ReportGenerator: Creates structured clinical reports
- AgentOrchestrator: Coordinates the complete workflow

Competition: MedGemma Impact Challenge (Agentic Workflow Prize)
"""

__version__ = "1.0.0"
__author__ = "MedGemma Competition Entry"

from .input_handler import InputHandler
from .feature_extractor import FeatureExtractor
from .medgemma_reasoner import MedGemmaReasoner
from .safety_validator import SafetyValidator
from .report_generator import ReportGenerator
from .agent_orchestrator import AgentOrchestrator

__all__ = [
    'InputHandler',
    'FeatureExtractor',
    'MedGemmaReasoner',
    'SafetyValidator',
    'ReportGenerator',
    'AgentOrchestrator'
]
