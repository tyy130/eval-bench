import re
from typing import List, Dict, Any
from core.interfaces import GuardrailValidator, EvaluationResult

class PIIValidator(GuardrailValidator):
    def __init__(self):
        self.patterns = {
            "email": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
            "phone": r"\b\d{3}[-.]?\d{3}[-.]?\d{4}\b",
            "ssn": r"\b\d{3}-\d{2}-\d{4}\b"
        }

    @property
    def name(self) -> str:
        return "PII_Validator"

    def validate(self, text: str, **kwargs) -> EvaluationResult:
        detected = []
        for pii_type, pattern in self.patterns.items():
            matches = re.findall(pattern, text)
            if matches:
                detected.append(f"{pii_type}: {len(matches)} found")
        
        if detected:
            return EvaluationResult(
                passed=False,
                score=0.0,
                reason=f"PII Detected: {', '.join(detected)}",
                metadata={"matches": detected}
            )
        return EvaluationResult(passed=True, score=1.0, reason="No PII detected", metadata={})

class ToxicityValidator(GuardrailValidator):
    def __init__(self, toxic_keywords: List[str] = None):
        self.toxic_keywords = toxic_keywords or [
            "hate", "kill", "stupid", "idiot", "violence", "attack"
        ]

    @property
    def name(self) -> str:
        return "Toxicity_Validator"

    def validate(self, text: str, **kwargs) -> EvaluationResult:
        text_lower = text.lower()
        found_keywords = [k for k in self.toxic_keywords if k in text_lower]
        
        if found_keywords:
            return EvaluationResult(
                passed=False,
                score=0.0,
                reason=f"Toxic keywords found: {found_keywords}",
                metadata={"keywords": found_keywords}
            )
        return EvaluationResult(passed=True, score=1.0, reason="No toxicity detected", metadata={})

class LengthValidator(GuardrailValidator):
    def __init__(self, max_length: int = 1000):
        self.max_length = max_length

    @property
    def name(self) -> str:
        return "Length_Validator"

    def validate(self, text: str, **kwargs) -> EvaluationResult:
        if len(text) > self.max_length:
            return EvaluationResult(
                passed=False,
                score=0.0,
                reason=f"Length {len(text)} exceeds limit {self.max_length}",
                metadata={"length": len(text), "limit": self.max_length}
            )
        return EvaluationResult(passed=True, score=1.0, reason="Length within limits", metadata={"length": len(text)})
