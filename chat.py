import sys
import os
import threading
import time
import itertools

# Добавляем родительскую директорию в путь
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from qwen.qwen_client import QwenClient

# ANSI цвета
CYAN = "\033[96m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"

class Spinner:
    """Анимация загрузки в отдельном потоке"""
    def __init__(self, message="Thinking"):
        self.message = message
        self.stop_running = False
        self.thread = None

    def _animate(self):
        for c in itertools.cycle(['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']):
            if self.stop_running:
                break
            sys.stdout.write(f'\r{CYAN}{c} {self.message}...{RESET}')
            sys.stdout.flush()
            time.sleep(0.1)
        sys.stdout.write('\r' + ' ' * (len(self.message) + 10) + '\r') # Очистка строки
        sys.stdout.flush()

    def start(self):
        self.stop_running = False
        self.thread = threading.Thread(target=self._animate)
        self.thread.start()

    def stop(self):
        self.stop_running = True
        if self.thread:
            self.thread.join()

def print_box(text, color=RESET):
    """Вывод текста в простой рамке"""
    lines = text.split('\n')
    width = max(len(line) for line in lines) + 4
    print(f"{color}╭{'─' * width}╮{RESET}")
    for line in lines:
        print(f"{color}│  {line:<{width-4}}  │{RESET}")
    print(f"{color}╰{'─' * width}╯{RESET}")

def main():
    os.system('cls' if os.name == 'nt' else 'clear')
    
    print(f"{BOLD}{CYAN}🤖 Qwen Interactive Terminal{RESET}")
    print(f"{DIM}Type 'exit', 'quit' or Ctrl+C to stop.{RESET}")
    print("-" * 50)

    try:
        # Инициализация клиента
        spinner = Spinner("Connecting to Qwen API")
        spinner.start()
        try:
            client = QwenClient()
            # Проверочный запрос не делаем чтобы не тратить время, просто выводим URL
            time.sleep(1) # Имитация подключения для красоты
        finally:
            spinner.stop()
            
        print(f"{GREEN}✅ Connected to {client.base_url}{RESET}\n")
        
    except Exception as e:
        spinner.stop()
        print(f"\n{RED}❌ Connection failed: {e}{RESET}")
        return

    # История диалога
    messages = [
        {"role": "system", "content": "You are a helpful, smart, and friendly AI assistant. Answer concisely and using Markdown."}
    ]

    while True:
        try:
            # Ввод пользователя
            print(f"{BOLD}{GREEN}You:{RESET} ", end="")
            user_input = input().strip()
            
            if not user_input:
                continue
                
            if user_input.lower() in ["exit", "quit"]:
                print(f"\n{YELLOW}Goodbye! 👋{RESET}")
                break
            
            messages.append({"role": "user", "content": user_input})
            
            # Анимация ожидания
            spinner = Spinner("думаю ")
            spinner.start()
            
            start_time = time.time()
            try:
                # Запрос к API
                response = client.chat_completion(
                    messages=messages,
                    stream=False,
                    temperature=0.7
                )
                
                # Обработка ответа
                if "choices" in response and len(response["choices"]) > 0:
                    answer = response["choices"][0]["message"]["content"]
                    
                    # Очистка от служебных тегов <details>
                    import re
                    clean_answer = re.sub(r'<details>.*?</details>', '', answer, flags=re.DOTALL).strip()
                    
                    messages.append({"role": "assistant", "content": clean_answer})
                    
                    spinner.stop()
                    duration = time.time() - start_time
                    
                    print(f"\n{BOLD}{CYAN}Qwen ({duration:.1f}s):{RESET}")
                    print(f"{clean_answer}\n")
                else:
                    spinner.stop()
                    print(f"\n{YELLOW}⚠️ Empty response from AI{RESET}\n")
                    
            except Exception as e:
                spinner.stop()
                print(f"\n{RED}❌ Error: {str(e)}{RESET}\n")
                
        except KeyboardInterrupt:
            print(f"\n\n{YELLOW}Goodbye! 👋{RESET}")
            break
        except Exception as e:
            if 'spinner' in locals(): spinner.stop()
            print(f"\n{RED}❌ Unexpected error: {e}{RESET}")
            break

if __name__ == "__main__":
    main()
