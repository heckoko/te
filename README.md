# Chess Robin — Full Telegram WebApp (local)

## Что включено
- FastAPI backend (`backend/app.py`) — API для ходов, объяснений, сохранения партий.
- Telegram bot skeleton (`backend/telegram_bot.py`) — отправляет клавиатуру с WebApp кнопкой (использует polling).
- Frontend (`frontend/`) — WebApp: доска, темы, уровень, объяснения.
- SQLite база `backend/chess.db` автоматически инициализируется.

## Как запустить локально (рекомендуется использовать ngrok для публичного URL WebApp)
1. Установи зависимости (рекомендуется venv):
   ```bash
   python -m venv venv
   source venv/bin/activate   # linux/mac
   venv\Scripts\activate    # windows
   pip install -r backend/requirements.txt
   ```

2. Настрой `.env` (или экспортируй переменные):
   - `BOT_TOKEN` — токен от @BotFather
   - `WEBAPP_URL` — публичный HTTPS URL, где будет доступен frontend (например, через ngrok `https://abcd.ngrok.io`).
   - `STOCKFISH_PATH` — (опционально) путь к локальному binary stockfish для сильного движка.

3. Запусти FastAPI сервер (в корне проекта):
   ```bash
   uvicorn backend.app:app --reload --host 0.0.0.0 --port 8000
   ```

4. Разверни публичный туннель на frontend (ngrok):
   ```bash
   ngrok http 8000
   ```
   У тебя появится публичный URL вида `https://abcd.ngrok.io`. Используй его как `WEBAPP_URL` и вставь в `.env`.

5. Запусти Telegram-бота (в отдельной консоли):
   ```bash
   export BOT_TOKEN=your_token_here
   export WEBAPP_URL=https://abcd.ngrok.io
   python backend/telegram_bot.py
   ```
   Затем в Telegram отправь `/start` боту — он пришлёт клавиатуру с кнопкой "Играть с Робином".

6. В Telegram нажми кнопку — WebApp откроется внутри приложения и будет загружать фронтенд с `https://abcd.ngrok.io`.

## Примечания
- Если `STOCKFISH_PATH` не задан, backend вернёт случайные ходы (демо).
- Для production нужно хостить frontend на HTTPS (Vercel/Netlify) и backend на надёжном хосте, а также подключить реальный движок Stockfish.
- Frontend использует Chessground + chess.js; backend — python-chess + optional stockfish via subprocess.

