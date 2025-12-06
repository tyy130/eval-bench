from typing import List, Dict, Any
from core.interfaces import GuardrailValidator
from guardrails.validators.standard import PIIValidator, ToxicityValidator, LengthValidator
from guardrails.validators.advanced import GibberishValidator, RefusalConsistencyValidator

class GuardrailEngine:
    def __init__(self):
        self.validators: List[GuardrailValidator] = [
            PIIValidator(),
            ToxicityValidator(),
            LengthValidator(max_length=2000),
            GibberishValidator(),
            RefusalConsistencyValidator()
        ]

    def add_validator(self, validator: GuardrailValidator):
        self.validators.append(validator)

    def validate(self, text: str) -> Dict[str, Any]:
        results = {}
        all_passed = True
        
        for validator in self.validators:
            result = validator.validate(text)
            results[validator.name] = {
                "passed": result.passed,
                "reason": result.reason,
                "metadata": result.metadata
            }
            if not result.passed:
                all_passed = False
                
        return {
            "is_valid": all_passed,
            "details": results
        }
