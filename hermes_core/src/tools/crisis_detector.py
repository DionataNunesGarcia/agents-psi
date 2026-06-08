import re
from pathlib import Path
from typing import Dict, List, Optional

import yaml


class CrisisDetector:
    def __init__(self, config_path: Optional[Path] = None):
        self.config_path = config_path or Path(__file__).parent.parent.parent / "config" / "crisis_patterns.yaml"
        self.patterns: Dict[str, List[str]] = {}
        self._load_patterns()

    def _load_patterns(self) -> None:
        if not self.config_path.exists():
            self.patterns = {}
            return
        with open(self.config_path, "r") as f:
            data = yaml.safe_load(f)
        raw = data.get("crisis_patterns", {})
        self.patterns = {
            category: [p.lower() for p in patterns]
            for category, patterns in raw.items()
        }

    def detect(self, text: str) -> Optional[str]:
        text_lower = text.lower()
        for category, patterns in self.patterns.items():
            for pattern in patterns:
                if re.search(re.escape(pattern), text_lower):
                    return category
        return None

    def is_crisis(self, text: str) -> bool:
        return self.detect(text) is not None

    def get_crisis_message(self) -> str:
        config_path = self.config_path
        if not config_path.exists():
            return (
                "🛑 Percebo que você está passando por um momento difícil. "
                "Por favor, ligue para o CVV 188."
            )
        with open(config_path, "r") as f:
            data = yaml.safe_load(f)
        return data.get("crisis_response", {}).get("message", "")
