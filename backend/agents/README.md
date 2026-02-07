# MedGemma Agentic Workflow - Lumbar Spine MRI Analysis

## Overview

This project implements a **multi-agent medical reasoning system** for analyzing lumbar spine MRI reports using MedGemma (or compatible medical LLM). It demonstrates a transparent, safety-first agentic workflow designed for the **MedGemma Impact Challenge**.

### Key Innovation: Agentic Workflow

Instead of a single black-box model, this system uses **5 specialized agents** that work together:

1. **Input Handler** - Validates input format (image paths or text reports)
2. **Feature Extractor** - Extracts structured medical features
3. **MedGemma Reasoner** - Performs clinical reasoning and severity grading
4. **Safety Validator** - Checks for errors, hallucinations, and inconsistencies
5. **Report Generator** - Creates professional clinical reports

Each agent's output is transparent and auditable, enabling human oversight and explanation.

## Quick Start

### Installation

```bash
cd agents
# No external dependencies required for demo - uses Python standard library
```

### Run Demo

```bash
# Run with default synthetic case
python main.py

# Run specific test case (1=moderate, 2=severe, 3=mild)
python main.py --case 2

# Run quietly (minimal output)
python main.py --quiet

# Save results to JSON
python main.py --save

# Run all three cases
python main.py --all-cases

# Interactive mode (enter your own report)
python main.py --interactive
```

## Architecture

```
Input → Agent 1 → Agent 2 → Agent 3 → Agent 4 → Agent 5 → Report
       (Parse)   (Extract) (Reason)  (Validate) (Generate)
```

### Agent Details

#### Agent 1: Input Handler
- Validates file paths or text input
- Structures data for processing
- Detects input type (image vs text)

#### Agent 2: Feature Extractor
- Parses MRI reports for findings
- Extracts spinal level, side, type
- Assigns confidence scores
- *In production: Would call MedGemma for feature extraction*

#### Agent 3: MedGemma Reasoner
- Grades severity (Mild/Moderate/Severe)
- Identifies affected nerve roots
- Predicts likely symptoms
- Assesses clinical urgency
- *Uses medical knowledge base (simulates MedGemma)*

#### Agent 4: Safety Validator
- Checks anatomical correctness (valid spinal levels)
- Detects logical contradictions
- Flags low confidence findings
- Identifies red flags (urgent findings)
- Validates severity consistency

#### Agent 5: Report Generator
- Creates structured radiology report
- Formats findings by spinal level
- Generates impression and recommendations
- Includes safety disclaimers

## Example Output

```
================================================================================
                    LUMBAR SPINE MRI REPORT
================================================================================
Report Date: 2026-02-07 14:30:00
Report Type: AI-Assisted Analysis (MedGemma Agentic Workflow)

CLINICAL HISTORY: AI-based analysis of lumbar spine imaging...

FINDINGS:
--------------------------------------------------------------------------------

L4-L5:
  • Neural Foraminal Narrowing (left): Moderate left neural foraminal narrowing...
    Severity: Moderate
    Clinical Note: Moderate Neural Foraminal Narrowing at L4-L5 (left) affecting L5 (left)...

IMPRESSION:
--------------------------------------------------------------------------------
1. Moderate degenerative changes
2. Moderate finding_001 with moderate clinical significance

Overall Assessment: Multilevel degenerative changes with 1 moderate finding(s)
Urgency Level: ROUTINE_REFERRAL

RECOMMENDATIONS:
--------------------------------------------------------------------------------
• Clinical correlation with patient symptoms is strongly recommended
• Conservative management: physical therapy, NSAIDs...
• Consider referral to spine specialist if symptoms persist
```

## File Structure

```
agents/
├── __init__.py              - Package initialization
├── main.py                  - Main entry point & demo
├── agent_orchestrator.py    - Workflow coordinator
├── input_handler.py         - Agent 1: Input validation
├── feature_extractor.py     - Agent 2: Feature extraction
├── medgemma_reasoner.py     - Agent 3: Clinical reasoning
├── safety_validator.py      - Agent 4: Safety checks
└── report_generator.py      - Agent 5: Report generation
```

## Synthetic Test Cases

### Case 1: Moderate Stenosis
- Moderate left L4-L5 foraminal narrowing
- Mild multi-level disc disease
- **Urgency:** Routine referral

### Case 2: Severe Stenosis
- Severe left L4-L5 foraminal stenosis
- Severe central canal stenosis (8mm)
- Grade 1 spondylolisthesis
- **Urgency:** Urgent

### Case 3: Mild Changes
- Age-appropriate mild degenerative changes
- No significant stenosis
- **Urgency:** Routine

## Why This Qualifies for MedGemma Competition

### ✅ Agentic Workflow
- **5 distinct agents** with clear responsibilities
- Each step produces auditable output
- Transparent reasoning chains

### ✅ Medical Domain Expertise
- Uses **medical terminology** (foraminal stenosis, radiculopathy, dermatomes)
- Applies **clinical guidelines** (severity grading, urgency classification)
- Simulates **MedGemma's medical reasoning** capabilities

### ✅ Safety-First Design
- **Multi-layer validation** (anatomical, logical, confidence)
- **Hallucination detection**
- **Human-in-the-loop triggers** for uncertain findings
- **Red flag detection** for urgent conditions

### ✅ Human-Centered
- Reports readable by both clinicians and patients
- Explainable reasoning at each step
- Clear severity grades with symptom predictions
- Professional radiology report format

### ✅ Privacy-Aware
- **No real patient data** - uses synthetic reports
- Can run **locally** (offline deployment)
- Suitable for **HIPAA-compliant** environments

## Implementation Notes

### Current State (Demo)
- Uses **simulated MedGemma** (rule-based medical knowledge)
- Deterministic outputs for reproducibility
- No external API calls required

### Production Integration
To use real MedGemma:

1. Update `medgemma_reasoner.py`:
```python
reasoner = MedGemmaReasoner(
    use_real_api=True,
    api_endpoint="http://localhost:11434"  # Ollama or Vertex AI
)
```

2. Add prompt templates to call MedGemma API
3. Parse JSON responses from MedGemma

The architecture supports drop-in replacement without changing other agents.

## Key Advantages

| Feature | Traditional CNN | This Agentic System |
|---------|----------------|---------------------|
| **Transparency** | Black box | Step-by-step reasoning |
| **Explainability** | None | Full reasoning traces |
| **Safety** | No checks | Multi-layer validation |
| **Flexibility** | Image only | Image or text input |
| **Error Detection** | None | Hallucination checks |
| **Clinical Language** | Labels only | Professional reports |

## Competition Submission

This code demonstrates:
1. **Technical Innovation**: Multi-agent architecture with MedGemma
2. **Clinical Utility**: Produces actionable clinical reports
3. **Safety Engineering**: Multiple validation layers
4. **Real-World Readiness**: Error handling, logging, human oversight

Perfect for **3-minute demo** + **3-page writeup** format.

## License

Educational/Competition Use - MedGemma Impact Challenge

## Disclaimer

This is a demonstration system for competition purposes. **NOT intended for clinical use.**
All outputs must be reviewed by licensed medical professionals before any clinical application.
