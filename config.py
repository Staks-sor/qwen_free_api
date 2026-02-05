"""
Конфигурация для Qwen API
"""

# API настройки
# Токен загружается из credentials.json или .env
API_BASE_URL = "https://qwen.aikit.club/v1"

# Модели
# Для этого прокси работает только пустая строка (авто-выбор на сервере)
AVAILABLE_MODELS = [
    ""
]

# Настройки по умолчанию
DEFAULT_MODEL = ""  # Пустая строка обязательна для этого прокси!
DEFAULT_TEMPERATURE = 0.7
DEFAULT_MAX_TOKENS = 2000
DEFAULT_TIMEOUT = 120  # Увеличили таймаут для длинных ответов
