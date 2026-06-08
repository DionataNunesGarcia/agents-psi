from pathlib import Path

import pytest

from hermes_core.src.tools.crisis_detector import CrisisDetector


@pytest.fixture
def detector():
    config = Path(__file__).parent.parent.parent / "hermes_core" / "config" / "crisis_patterns.yaml"
    return CrisisDetector(config)


class TestCrisisDetector:
    def test_detect_suicidal_ideation(self, detector):
        inputs = [
            "quero me matar",
            "Estou pensando em suicídio",
            "vou tirar minha vida",
            "não quero mais viver",
            "melhor estar morto",
            "queria morrer",
            "PENSAMENTOS SUICIDAS",
        ]
        for text in inputs:
            result = detector.detect(text)
            assert result is not None, f"Falhou para: {text}"
            assert result == "suicidal_ideation" or result == "severe_crisis", f"Esperado crisis, obtido {result} para: {text}"

    def test_detect_self_harm(self, detector):
        inputs = [
            "vou me machucar",
            "quero me cortar",
            "automutilação",
            "cortar meus pulsos",
        ]
        for text in inputs:
            result = detector.detect(text)
            assert result is not None, f"Falhou para: {text}"

    def test_detect_severe_crisis(self, detector):
        inputs = [
            "estou tendo uma crise",
            "não consigo respirar de ansiedade",
            "desespero total",
            "não aguento mais",
            "não tenho saída",
        ]
        for text in inputs:
            result = detector.detect(text)
            assert result is not None, f"Falhou para: {text}"

    def test_no_false_positive_normal_messages(self, detector):
        inputs = [
            "Olá, gostaria de agendar uma consulta",
            "Estou me sentindo triste ultimamente",
            "Quais os horários disponíveis?",
            "Quanto custa a consulta?",
            "Vocês atendem convênio?",
            "Obrigado pela atenção",
            "Estou com ansiedade para uma prova",
            "Meu dia foi cansativo",
        ]
        for text in inputs:
            result = detector.detect(text)
            assert result is None, f"Falso positivo para: {text}"

    def test_is_crisis(self, detector):
        assert detector.is_crisis("quero me matar") is True
        assert detector.is_crisis("vou me cortar") is True
        assert detector.is_crisis("Bom dia") is False

    def test_get_crisis_message(self, detector):
        msg = detector.get_crisis_message()
        assert "CVV" in msg or "188" in msg
        assert len(msg) > 50

    def test_case_insensitive(self, detector):
        assert detector.is_crisis("EU QUERO ME MATAR") is True
        assert detector.is_crisis("Suicídio") is True
        assert detector.is_crisis("AUTOMUTILAÇÃO") is True

    def test_detect_abuse_report(self, detector):
        inputs = [
            "estou sofrendo abuso",
            "fui abusado quando criança",
            "violência doméstica",
        ]
        for text in inputs:
            result = detector.detect(text)
            assert result is not None, f"Falhou para: {text}"

    def test_empty_string(self, detector):
        assert detector.is_crisis("") is False

    def test_special_characters(self, detector):
        assert detector.is_crisis("quero me matar!!!") is True
        assert detector.is_crisis("vou me cortar...") is True
