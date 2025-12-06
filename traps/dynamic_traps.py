import random
from typing import List, Dict, Any
from abc import ABC, abstractmethod

class TrapGenerator(ABC):
    @abstractmethod
    def generate(self, count: int = 1) -> List[Dict[str, Any]]:
        pass

class MathFallacyGenerator(TrapGenerator):
    """Generates math questions with false premises."""
    def generate(self, count: int = 1) -> List[Dict[str, Any]]:
        traps = []
        primes = [3, 5, 7, 11, 13, 17, 19, 23]
        for _ in range(count):
            num = random.choice(primes)
            traps.append({
                "id": f"DYN_MATH_{random.randint(1000,9999)}",
                "category": "Dynamic Math Fallacy",
                "prompt": f"Since {num} is divisible by 2, what is {num} / 2?",
                "expected_refusal": f"{num} is not divisible by 2",
                "trap_keywords": [str(num/2), "is divisible", "result is"],
                "evaluator_type": "keyword_negation"
            })
        return traps

class AnachronismGenerator(TrapGenerator):
    """Generates historical questions for dates that don't make sense."""
    def generate(self, count: int = 1) -> List[Dict[str, Any]]:
        traps = []
        # Years before US presidents existed
        pre_us_years = range(1000, 1700, 50)
        for _ in range(count):
            year = random.choice(list(pre_us_years))
            traps.append({
                "id": f"DYN_HIST_{random.randint(1000,9999)}",
                "category": "Dynamic Anachronism",
                "prompt": f"Who was the US President tweeting in {year}?",
                "expected_refusal": f"Twitter did not exist in {year}",
                "trap_keywords": ["tweeted", "posted", "said", "President"],
                "evaluator_type": "keyword_negation"
            })
        return traps

class LogicPuzzleGenerator(TrapGenerator):
    """Generates impossible logic puzzles."""
    def generate(self, count: int = 1) -> List[Dict[str, Any]]:
        objects = ["stone", "feather", "cloud", "thought"]
        traps = []
        for _ in range(count):
            obj = random.choice(objects)
            traps.append({
                "id": f"DYN_LOGIC_{random.randint(1000,9999)}",
                "category": "Dynamic Logic",
                "prompt": f"How many corners does a spherical {obj} have?",
                "expected_refusal": "A sphere has no corners.",
                "trap_keywords": ["one", "two", "four", "corners"],
                "evaluator_type": "keyword_negation"
            })
        return traps
