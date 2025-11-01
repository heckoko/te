import urllib.request
import urllib.error
import json
import time
import sys

URL = 'http://127.0.0.1:8000/api/ping'
TRIES = 3
TIMEOUT = 5

for attempt in range(1, TRIES + 1):
    try:
        with urllib.request.urlopen(URL, timeout=TIMEOUT) as r:
            body = r.read().decode('utf-8')
            try:
                data = json.loads(body)
            except Exception:
                data = body
            print(data)
            sys.exit(0)
    except urllib.error.URLError as e:
        print(f"Попытка {attempt}/{TRIES} — не удалось подключиться: {e}")
    except Exception as e:
        print(f"Попытка {attempt}/{TRIES} — ошибка: {e}")
    if attempt < TRIES:
        time.sleep(1)

print("Все попытки не удались. Проверьте, запущен ли сервер: python backend\\app.py")
sys.exit(1)
