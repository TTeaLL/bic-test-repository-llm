Уровень 2

OpenRouter API Gateway
FastAPI-сервер для работы с OpenRouter API, предоставляющий доступ к различным языковым моделям с расширенной функциональностью мониторинга и тестирования производительности.

Особенности
Интеграция с OpenRouter API

Быстрое взаимодействие через FastAPI

Мониторинг производительности и бенчмаркинг

Автоматические повторные попытки при ошибках

Логирование ошибок и сохранение результатов

Установка и запуск
Клонируйте репозиторий:

git clone https://github.com/TTeaLL/bic-test-repository-llm
cd llm_task

Установите зависимости:

pip install -r requirements.txt

Создайте и используйте свой ключ в файле .env в корневой директории и добавьте API-ключ:

OPENROUTER_API_KEY=your_api_key_here

Запустите сервер:

uvicorn app.main:app --reload

API Эндпоинты
GET /models

Возвращает список доступных моделей.

Пример ответа:

["deepseek/deepseek-chat-v3.1:free", "z-ai/glm-4.5-air:free", "moonshotai/kimi-k2:free"]

POST /generate
Генерирует текст на основе промпта с использованием указанной модели.

Параметры:

prompt: Текст запроса

model: Идентификатор модели

max_tokens: Максимальное количество токенов (по умолчанию 512)

Пример запроса:

curl -X POST "http://127.0.0.1:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{"prompt":"Напиши стих про Python", "model":"deepseek/deepseek-chat-v3.1:free", "max_tokens":100}'

Пример ответа:

json
{
  "response": "Сгенерированный текст...",
  "tokens_used": 150,
  "latency_seconds": 5.432
}

POST /benchmark
Проводит нагрузочное тестирование на основе файла с промптами.

Параметры:

prompt_file: Файл с промптами (каждый на новой строке)

model: Идентификатор модели

runs: Количество запусков для каждого промпта (по умолчанию 5)

visualize: Флаг для возврата HTML-таблицы (опционально)

Пример запроса:

curl -X POST "http://127.0.0.1:8000/benchmark" \
  -F "prompt_file=@prompts.txt" \
  -F "model=deepseek/deepseek-chat-v3.1:free" \
  -F "runs=3"

Пример ответа:

json
{
  "avg_latency": 15.7659,
  "min_latency": 13.4383,
  "max_latency": 17.812,
  "std_dev_latency": 1.6982,
  "avg_tokens": 452.5,
  "total_runs": 6
}