import requests
import json
import os
from typing import Generator, List, Dict, Optional, Union
from pathlib import Path
try:
    from .config import API_BASE_URL, DEFAULT_MODEL
except ImportError:
    # Support running the repository directly, for example via `python chat.py`.
    from config import API_BASE_URL, DEFAULT_MODEL

class QwenClient:
    def __init__(self, api_token: Optional[str] = None, base_url: str = API_BASE_URL):
        self.api_token = api_token or self._load_token_from_credentials()
        self.base_url = base_url.rstrip('/')
        
        if not self.api_token:
             # Fallback to env or config if needed, but warning here
             print("⚠️ Warning: No API token provided and none found in credentials.json")

    def _load_token_from_credentials(self) -> Optional[str]:
        """Загрузка токена из qwen/credentials.json"""
        try:
            creds_path = Path(__file__).parent / "credentials.json"
            if creds_path.exists():
                with open(creds_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    if "sessions" in data and len(data["sessions"]) > 0:
                        return data["sessions"][0].get("qwen_credentials", {}).get("access_token")
        except Exception as e:
            print(f"Error loading credentials: {e}")
        return None

    def _get_headers(self) -> Dict[str, str]:
        """Заголовки для имитации браузера (обход WAF)"""
        return {
            "Authorization": f"Bearer {self.api_token}",
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/121.0.0.0 Safari/537.36",
            "Origin": "https://chat.qwen.ai",
            "Referer": "https://chat.qwen.ai/",
            "X-Requested-With": "XMLHttpRequest",
            "Accept": "application/json",
        }

    def chat_completion(
        self,
        messages: List[Dict[str, str]],
        model: str = DEFAULT_MODEL,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
        stream: bool = False
    ) -> Union[Dict, Generator]:
        """
        Отправка запроса к моделям Qwen (Chat Completion).
        """
        url = f"{self.base_url}/chat/completions"
        headers = self._get_headers()
        
        payload = {
            "model": model, 
            "messages": messages,
            "temperature": temperature,
            "stream": stream
        }
        
        if max_tokens:
            payload["max_tokens"] = max_tokens

        try:
            response = requests.post(url, headers=headers, json=payload, stream=stream, timeout=60)
            
            if response.status_code != 200:
                raise Exception(f"API Error: {response.status_code} - {response.text}")

            else:
                return response.json()
                
        except Exception as e:
            # Логирование ошибки можно добавить здесь
            raise

    def _stream_response(self, response) -> Generator:
        """Обработка потокового ответа"""
        for line in response.iter_lines():
            if line:
                line = line.decode('utf-8')
                if line.startswith('data: '):
                    data_str = line[6:]
                    if data_str.strip() == '[DONE]':
                        break
                    try:
                        data = json.loads(data_str)
                        yield data
                    except json.JSONDecodeError:
                        continue

    def simple_ask(self, prompt: str, system_prompt: str = "You are a helpful assistant.") -> str:
        """
        Простой метод для получения ответа (строки) на вопрос.
        """
        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ]
        
        response = self.chat_completion(messages, stream=False)
        
        try:
            return response['choices'][0]['message']['content']
        except (KeyError, IndexError):
            return ""
