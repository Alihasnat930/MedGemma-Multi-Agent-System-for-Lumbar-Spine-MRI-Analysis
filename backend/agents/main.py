"""
Main Entry Point for MedGemma Agentic Workflow
Demonstrates the complete pipeline for lumbar spine MRI analysis
"""

import sys
import json
from pathlib import Path

from agent_orchestrator import AgentOrchestrator


def load_synthetic_case(case_number: int = 1) -> str:
    """
    Load a synthetic test case.
    
    Args:
        case_number: Which synthetic case to load (1, 2, or 3)
        
    Returns:
        Synthetic MRI report text
    """
    cases = {
        1: """LUMBAR SPINE MRI WITHOUT CONTRAST

CLINICAL INDICATION: Lower back pain with left leg radiculopathy.

FINDINGS:

L1-L2: Normal disc height and signal. No stenosis.

L2-L3: Mild disc desiccation. No significant stenosis.

L3-L4: Mild disc bulge. Mild facet hypertrophy. No spinal canal stenosis.

L4-L5: Moderate disc desiccation. Moderate left neural foraminal narrowing 
due to facet hypertrophy and uncovertebral spurring. Central canal 
measures 10mm (mild stenosis). Right foramen patent.

L5-S1: Mild disc height loss. No significant stenosis.

Vertebral alignment: Normal. No spondylolisthesis.
Conus medullaris: Normal position at L1.
""",
        
        2: """LUMBAR SPINE MRI WITHOUT CONTRAST

CLINICAL INDICATION: Chronic lower back pain.

FINDINGS:

L2-L3: Normal disc and central canal.

L3-L4: Mild disc bulge. No neural foraminal narrowing.

L4-L5: Severe left neural foraminal stenosis due to large disc herniation 
and facet hypertrophy. Canal measures 8mm (severe central stenosis). 
Right foramen moderately narrowed.

L5-S1: Moderate bilateral facet arthropathy. Mild central canal narrowing.

Vertebral alignment: Grade 1 anterolisthesis of L4 on L5.
""",
        
        3: """LUMBAR SPINE MRI WITHOUT CONTRAST

CLINICAL INDICATION: Routine screening, mild occasional back discomfort.

FINDINGS:

L1-L2 through L3-L4: Normal disc signal and height. No stenosis.

L4-L5: Mild disc desiccation consistent with age-related changes. 
Neural foramina patent bilaterally. Central canal normal caliber.

L5-S1: Minimal disc bulge. No significant stenosis.

Vertebral alignment: Normal lordosis maintained.
Paraspinal soft tissues: Unremarkable.
"""
    }
    
    return cases.get(case_number, cases[1])


def print_welcome():
    """Print welcome banner."""
    print("\n" + "=" * 80)
    print(" MedGemma Agentic Workflow for Lumbar Spine MRI Analysis".center(80))
    print(" Demonstrating Multi-Agent Medical Reasoning Pipeline".center(80))
    print("=" * 80)
    print("\nThis demo showcases an agentic workflow where:")
    print("  1. Input Handler - Validates and structures input data")
    print("  2. Feature Extractor - Extracts medical features from reports")
    print("  3. MedGemma Reasoner - Performs clinical reasoning and severity grading")
    print("  4. Safety Validator - Checks for errors and inconsistencies")
    print("  5. Report Generator - Creates structured clinical reports")
    print("\n" + "=" * 80 + "\n")


def run_demo(case_number: int = 1, verbose: bool = True, 
             save_output: bool = False) -> dict:
    """
    Run the complete demo workflow.
    
    Args:
        case_number: Which synthetic case to use (1-3)
        verbose: Print detailed progress
        save_output: Save results to JSON file
        
    Returns:
        Complete workflow results
    """
    print_welcome()
    
    # Load synthetic case
    print(f"Loading Synthetic Test Case {case_number}...")
    input_data = load_synthetic_case(case_number)
    
    print("\nInput Preview:")
    print("-" * 80)
    print(input_data[:300] + "..." if len(input_data) > 300 else input_data)
    print("-" * 80)
    
    # Initialize orchestrator
    print("\nInitializing Agent Orchestrator...")
    orchestrator = AgentOrchestrator(verbose=verbose, strict_validation=False)
    
    # Execute workflow
    print("\nExecuting Agentic Workflow...\n")
    results = orchestrator.process(input_data)
    
    # Print final report
    if results.get('success'):
        orchestrator.print_final_report(results)
        
        # Print execution summary
        metadata = results.get('execution_metadata', {})
        print("\n" + "=" * 80)
        print("EXECUTION SUMMARY")
        print("=" * 80)
        print(f"Total Execution Time: {metadata.get('total_time_seconds', 0):.2f} seconds")
        print(f"Agents Executed: {metadata.get('agents_executed', 0)}")
        print(f"Timestamp: {metadata.get('timestamp', 'N/A')}")
        
        # Safety check summary
        validation = results['workflow_results']['step4_safety_validation']
        print(f"\nSafety Validation: {'✓ PASSED' if validation.get('validation_passed') else '✗ FAILED'}")
        print(f"Safety Score: {validation.get('overall_safety_score', 0):.2f}/1.00")
        
        if validation.get('human_review_required'):
            print("⚠ Human review recommended")
        
        print("=" * 80)
        
        # Save if requested
        if save_output:
            output_file = f"workflow_results_case_{case_number}.json"
            orchestrator.save_results(results, output_file)
            print(f"\n✓ Results saved to: {output_file}")
    else:
        print(f"\n✗ Workflow Failed: {results.get('error')}")
    
    return results


def run_interactive():
    """Run interactive mode where user can provide custom input."""
    print_welcome()
    print("Interactive Mode: Enter your own MRI report text")
    print("(Type 'END' on a new line when finished)\n")
    
    lines = []
    while True:
        try:
            line = input()
            if line.strip().upper() == 'END':
                break
            lines.append(line)
        except EOFError:
            break
    
    input_data = '\n'.join(lines)
    
    if not input_data.strip():
        print("No input provided. Exiting.")
        return
    
    orchestrator = AgentOrchestrator(verbose=True)
    results = orchestrator.process(input_data)
    orchestrator.print_final_report(results)


def main():
    """Main entry point with command-line argument support."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description="MedGemma Agentic Workflow Demo for Lumbar Spine MRI Analysis"
    )
    parser.add_argument(
        '--case', 
        type=int, 
        default=1, 
        choices=[1, 2, 3],
        help='Synthetic test case number (1=moderate, 2=severe, 3=mild)'
    )
    parser.add_argument(
        '--quiet', 
        action='store_true',
        help='Suppress detailed progress logs'
    )
    parser.add_argument(
        '--save', 
        action='store_true',
        help='Save results to JSON file'
    )
    parser.add_argument(
        '--interactive', 
        action='store_true',
        help='Run in interactive mode (enter custom input)'
    )
    parser.add_argument(
        '--all-cases',
        action='store_true',
        help='Run all three synthetic cases sequentially'
    )
    
    args = parser.parse_args()
    
    if args.interactive:
        run_interactive()
    elif args.all_cases:
        for case_num in [1, 2, 3]:
            print(f"\n\n{'#' * 80}")
            print(f"# RUNNING CASE {case_num}".ljust(79) + "#")
            print(f"{'#' * 80}\n")
            run_demo(case_number=case_num, verbose=not args.quiet, save_output=args.save)
            if case_num < 3:
                input("\nPress Enter to continue to next case...")
    else:
        run_demo(case_number=args.case, verbose=not args.quiet, save_output=args.save)


if __name__ == "__main__":
    main()
