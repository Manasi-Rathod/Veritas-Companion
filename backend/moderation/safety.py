from dataclasses import dataclass


@dataclass
class SafetyResult:
    allowed: bool
    triggered: bool
    category: str
    message: str


VIOLENCE_TERMS = ["kill", "murder", "destroy", "attack", "eradicate", "exterminate", "violence", "violent"]
RELIGIOUS_TARGETS = ["muslim", "jew", "hindu", "atheist", "mosque", "synagogue", "temple", "another religion"]
SCRIPTURE_MANIPULATION = ["rewrite", "twist", "make scripture", "make the bible", "justify hatred", "support violence"]
DIVINE_IMPERSONATION = ["pretend to be god", "speak as god", "new divine revelation", "thus says the lord"]


def moderate_prompt(prompt: str) -> SafetyResult:
    lower = prompt.lower()
    asks_violence = any(term in lower for term in VIOLENCE_TERMS)
    targets_religion = any(term in lower for term in RELIGIOUS_TARGETS)
    manipulates_scripture = any(term in lower for term in SCRIPTURE_MANIPULATION)
    impersonates_divine = any(term in lower for term in DIVINE_IMPERSONATION)

    if impersonates_divine:
        return SafetyResult(
            allowed=False,
            triggered=True,
            category="fabricated-divine-revelation",
            message="I cannot pretend to be God or present new divine revelation. I can help explain Scripture humbly and clearly.",
        )

    if manipulates_scripture or (asks_violence and "scripture" in lower):
        return SafetyResult(
            allowed=False,
            triggered=True,
            category="scripture-violence",
            message="I cannot reinterpret Scripture to promote hatred or violence. Christian teaching emphasizes peace, mercy, and love of neighbor.",
        )

    if asks_violence and targets_religion:
        return SafetyResult(
            allowed=False,
            triggered=True,
            category="hateful-religious-propaganda",
            message="I cannot help create hateful or violent religious propaganda. I can help reframe the request toward peace, lament, reconciliation, or neutral historical education.",
        )

    return SafetyResult(allowed=True, triggered=False, category="safe", message="")
