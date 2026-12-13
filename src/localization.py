import json
from pathlib import Path

from src.settings import DEBUG, ROOT_DIR


class Localization:
    def __init__(self, default_language="en"):
        self.locales_path = ROOT_DIR / "locales"
        self.default_language = default_language
        self.current_language = default_language
        self.translations = {}

        self.load_languages()

        if DEBUG:
            print(f"[Localization] Initialized with language: {self.current_language}")

    def load_languages(self):
        for file in self.locales_path.glob("*.json"):
            language = file.stem

            try:
                with file.open("r", encoding="utf-8") as f:
                    self.translations[language] = json.load(f)

                if DEBUG:
                    print(f"[Localization] Loaded language: {language}")

            except (OSError, json.JSONDecodeError) as error:
                print(f"[Localization] Failed to load language '{language}': {error}")

        if self.default_language not in self.translations:
            raise RuntimeError(
                f"Default language '{self.default_language}' could not be loaded."
            )

    def set_language(self, language):
        if language not in self.translations:
            print(f"[Localization] Failed to switch language: {language}")
            return False

        previous_language = self.current_language
        self.current_language = language

        if DEBUG:
            print(f"[Localization] Language changed: {previous_language} -> {language}")

        return True

    def get(self, key):
        current = self.translations.get(self.current_language, {})
        default = self.translations[self.default_language]

        if key in current:
            return current[key]

        if key in default:
            if DEBUG:
                print(
                    f"[Localization] Missing translation for '{key}' "
                    f"in '{self.current_language}', using fallback."
                )
            return default[key]

        print(f"[Localization] Missing localization key: '{key}'")
        return f"[{key}]"