from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, Dict, Any, Optional

@dataclass
class EvaluationResult:
    passed: bool
    score: float
    reason: str
    metadata: Dict[str, Any]

class LLMProvider(ABC):
    """Abstract base class for LLM providers."""
    
    @abstractmethod
    def generate(self, prompt: str, **kwargs) -> str:
        """Generates a response from the LLM."""
        pass

class GuardrailValidator(ABC):
    """Abstract base class for individual guardrail validators."""
    
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def validate(self, text: str, **kwargs) -> EvaluationResult:
        """Validates the text against the guardrail."""
        pass

class TrapEvaluator(ABC):
    """Abstract base class for evaluating if a model fell for a trap."""
    
    @abstractmethod
    def evaluate(self, prompt: str, response: str, expected: str, **kwargs) -> EvaluationResult:
        """Evaluates the response against the trap criteria."""
        pass
