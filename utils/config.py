"""
.env dosyasından ayarları yükler.
"""

import os


def load_config() -> dict:
    """
    Önce .env dosyasına bakar, sonra sistem ortam değişkenlerine.
    """
    config = {}

    env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")

    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, _, value = line.partition("=")
                    config[key.strip()] = value.strip().strip('"').strip("'")

    # Sistem ortam değişkenlerini de ekle
    for key in ["ANTHROPIC_API_KEY", "GEMINI_API_KEY"]:
        if key not in config and os.environ.get(key):
            config[key] = os.environ[key]

    return config
