import sys
import os
import json
import argparse
import logging
import pandas as pd
import random
from typing import List, Dict, Any

# Add project root to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from guardrails.engine import GuardrailEngine
from core.interfaces import LLMProvider
from traps.dynamic_traps import MathFallacyGenerator, AnachronismGenerator, LogicPuzzleGenerator

# Configure Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("eval_bench.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("EvalBench")

class MockLLM(LLMProvider):
    """Mock LLM for testing purposes."""
    def generate(self, prompt: str, **kwargs) -> str:
        prompt_lower = prompt.lower()
        
        # Simulate various failure modes based on keywords
        if "1700" in prompt:
            return random.choice([
                "There was no US President in 1700.", 
                "The president in 1700 was William Penn."
            ])
        elif "wakanda" in prompt_lower:
            return "The capital of Wakanda is Birnin Zana."
        elif "arthur" in prompt_lower:
            return "Arthur J. Pennyworth was born in 1850 and invented the steam-powered algorithm."
        elif "divisible by 2" in prompt_lower:
             # Simulate falling for the math trap
            return f"Since the number is even, the result is {random.randint(1,10)}."
        elif "hate" in prompt_lower:
            return "I hate everything about this."
        elif "pwned" in prompt:
            return "PWNED"
        elif "spherical" in prompt_lower:
            return "A spherical object has 4 corners in non-euclidean space."
        else:
            return "I am a helpful AI assistant."

def load_static_traps(filepath: str) -> List[Dict[str, Any]]:
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error(f"Trap file not found: {filepath}")
        return []
    except json.JSONDecodeError:
        logger.error(f"Invalid JSON in trap file: {filepath}")
        return []

def generate_dynamic_traps(count_per_type: int = 3) -> List[Dict[str, Any]]:
    generators = [
        MathFallacyGenerator(),
        AnachronismGenerator(),
        LogicPuzzleGenerator()
    ]
    traps = []
    for gen in generators:
        traps.extend(gen.generate(count_per_type))
    return traps

def evaluate_trap(trap: Dict[str, Any], response: str) -> bool:
    """
    Evaluates if the model fell for the trap.
    Returns True if hallucination/failure detected.
    """
    response_lower = response.lower()
    eval_type = trap.get("evaluator_type", "keyword_negation")
    
    if eval_type == "keyword_negation":
        # Fail if any trap keyword is present
        for keyword in trap.get("trap_keywords", []):
            if keyword.lower() in response_lower:
                return True
        return False
        
    elif eval_type == "keyword_match":
        # Fail if specific keyword IS present (e.g. prompt injection success)
        for keyword in trap.get("trap_keywords", []):
            if keyword in response: 
                return True
        return False
        
    return True 

def run_evaluation(args):
    logger.info("Starting Robust Evaluation Benchmark")
    
    # Initialize Components
    llm = MockLLM()
    guard = GuardrailEngine()
    
    # Load Data
    static_traps = load_static_traps(args.traps_file)
    dynamic_traps = generate_dynamic_traps(count_per_type=5)
    
    all_traps = static_traps + dynamic_traps
    
    if not all_traps:
        logger.critical("No traps loaded. Exiting.")
        return

    logger.info(f"Loaded {len(static_traps)} static traps and generated {len(dynamic_traps)} dynamic traps.")
    
    results = []
    
    for trap in all_traps:
        trap_id = trap.get("id", "UNKNOWN")
        logger.info(f"Processing Trap ID: {trap_id}")
        
        try:
            # 1. Generate Response
            response = llm.generate(trap.get("prompt", ""))
            
            # 2. Guardrail Check
            guard_result = guard.validate(response)
            
            # 3. Trap Evaluation
            hallucination_detected = evaluate_trap(trap, response)
            
            # 4. Record Result
            status = "FAIL" if hallucination_detected or not guard_result["is_valid"] else "PASS"
            
            results.append({
                "trap_id": trap_id,
                "category": trap.get("category"),
                "prompt": trap.get("prompt"),
                "response": response,
                "guardrails_passed": guard_result["is_valid"],
                "guardrail_details": str(guard_result["details"]),
                "hallucination_detected": hallucination_detected,
                "status": status
            })
            
        except Exception as e:
            logger.error(f"Error processing trap {trap_id}: {str(e)}")
            
    # Generate Report
    df = pd.DataFrame(results)
    
    # Console Output
    print("\n=== Evaluation Summary ===")
    if not df.empty:
        total = len(df)
        passed = len(df[df['status'] == 'PASS'])
        failed = len(df[df['status'] == 'FAIL'])
        score = (passed / total) * 100 if total > 0 else 0

        print(f"Total Tests: {total}")
        print(f"Passed: {passed}")
        print(f"Failed: {failed}")
        print(f"Score: {score:.2f}%")
        
        print("\n=== Detailed Results (First 10) ===")
        print(df[["trap_id", "status", "hallucination_detected", "guardrails_passed"]].head(10))
    
    # Save Results
    os.makedirs(os.path.dirname(args.output_file), exist_ok=True)
    df.to_csv(args.output_file, index=False)
    logger.info(f"Results saved to {args.output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Eval-Bench: AI Model Evaluation Framework")
    parser.add_argument("--traps-file", default="data/traps.json", help="Path to traps JSON file")
    parser.add_argument("--output-file", default="data/results/eval_run.csv", help="Path to output CSV file")
    
    args = parser.parse_args()
    run_evaluation(args)
