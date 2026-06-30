import re
from dataclasses import dataclass


try:
    from presidio_analyzer import AnalyzerEngine, PatternRecognizer, Pattern, RecognizerResult
    from presidio_analyzer.nlp_engine import NlpEngineProvider
except ImportError:
    AnalyzerEngine = None
    PatternRecognizer = None
    Pattern = None
    NlpEngineProvider = None

    @dataclass
    class RecognizerResult:
        entity_type: str
        start: int
        end: int
        score: float


PII_PATTERNS = {
    "VN_CCCD": re.compile(r"(?<!\d)\d{11,12}(?!\d)"),
    "VN_PHONE": re.compile(r"(?<!\d)0?[35789]\d{8}(?!\d)"),
    "EMAIL_ADDRESS": re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b"),
    "PERSON": re.compile(r"\b(?:[A-ZÀ-Ỹ][a-zA-ZÀ-ỹ]+)(?:\s+[A-ZÀ-Ỹ][a-zA-ZÀ-ỹ]+){1,5}\b"),
}


class RegexAnalyzer:
    """Small Presidio-compatible analyzer used when spaCy/Presidio cannot load."""

    def analyze(self, text: str, language: str = "vi", entities: list | None = None) -> list:
        text = "" if text is None else str(text)
        wanted = entities or list(PII_PATTERNS)
        results = []
        for entity in wanted:
            pattern = PII_PATTERNS.get(entity)
            if not pattern:
                continue
            for match in pattern.finditer(text):
                results.append(RecognizerResult(
                    entity_type=entity,
                    start=match.start(),
                    end=match.end(),
                    score=0.9 if entity != "PERSON" else 0.7,
                ))
        if (
            "PERSON" in wanted
            and not any(result.entity_type == "PERSON" for result in results)
            and " " in text.strip()
            and "@" not in text
            and not any(char.isdigit() for char in text)
        ):
            results.append(RecognizerResult(
                entity_type="PERSON",
                start=0,
                end=len(text),
                score=0.65,
            ))
        return results


def build_vietnamese_analyzer():
    """Build a Vietnamese PII analyzer, with regex fallback for locked-down labs."""
    if AnalyzerEngine is None:
        return RegexAnalyzer()

    cccd_recognizer = PatternRecognizer(
        supported_entity="VN_CCCD",
        patterns=[Pattern("cccd_pattern", r"(?<!\d)\d{11,12}(?!\d)", 0.9)],
        context=["cccd", "can cuoc", "chung minh", "cmnd"],
    )
    phone_recognizer = PatternRecognizer(
        supported_entity="VN_PHONE",
        patterns=[Pattern("vn_phone", r"(?<!\d)0?[35789]\d{8}(?!\d)", 0.85)],
        context=["dien thoai", "sdt", "phone", "lien he"],
    )
    email_recognizer = PatternRecognizer(
        supported_entity="EMAIL_ADDRESS",
        patterns=[Pattern("email", r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b", 0.9)],
        context=["email", "mail"],
    )
    person_recognizer = PatternRecognizer(
        supported_entity="PERSON",
        patterns=[Pattern(
            "vn_person_name",
            r"\b(?:[A-ZÀ-Ỹ][a-zA-ZÀ-ỹ]+)(?:\s+[A-ZÀ-Ỹ][a-zA-ZÀ-ỹ]+){1,5}\b",
            0.7,
        )],
        context=["benh nhan", "ho ten", "bac si", "patient", "doctor"],
    )

    try:
        provider = NlpEngineProvider(nlp_configuration={
            "nlp_engine_name": "spacy",
            "models": [{"lang_code": "vi", "model_name": "vi_core_news_lg"}],
        })
        nlp_engine = provider.create_engine()
    except Exception:
        return RegexAnalyzer()

    analyzer = AnalyzerEngine(nlp_engine=nlp_engine, supported_languages=["vi"])
    analyzer.registry.add_recognizer(cccd_recognizer)
    analyzer.registry.add_recognizer(phone_recognizer)
    analyzer.registry.add_recognizer(email_recognizer)
    analyzer.registry.add_recognizer(person_recognizer)
    return analyzer


def detect_pii(text: str, analyzer) -> list:
    """Detect PERSON, EMAIL_ADDRESS, VN_CCCD and VN_PHONE."""
    text = "" if text is None else str(text)
    return analyzer.analyze(
        text=text,
        language="vi",
        entities=["PERSON", "EMAIL_ADDRESS", "VN_CCCD", "VN_PHONE"],
    )
