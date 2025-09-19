import os
import requests
from tenacity import retry, stop_after_attempt, wait_exponential
import logging

logging.basicConfig(filename="server_logs.txt", level=logging.ERROR)

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


def get_api_key():
    api_key = os.getenv("OPENROUTER_API_KEY")

    if not api_key:
        try:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            env_path = os.path.join(base_dir, '..', '.env')
            with open(env_path, 'r') as f:
                for line in f:
                    if line.startswith('OPENROUTER_API_KEY='):
                        api_key = line.split('=', 1)[1].strip()
                        break
        except Exception as e:
            logging.error(f"Error reading .env file: {str(e)}")

    return api_key


API_KEY = get_api_key()

print(f"OpenRouter API_KEY loaded: {API_KEY is not None}")
if API_KEY:
    print(f"OpenRouter API_KEY: {API_KEY[:15]}...")
else:
    print("WARNING: OPENROUTER_API_KEY not found!")


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
def generate_completion(prompt: str, model: str, max_tokens: int = 512):
    if not API_KEY:
        error_msg = "OPENROUTER_API_KEY not found in environment variables"
        logging.error(error_msg)
        raise ValueError(error_msg)

    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": max_tokens
    }

    try:
        response = requests.post(OPENROUTER_URL, json=payload, headers=headers, timeout=30)

        if response.status_code == 401:
            error_msg = "Invalid API key (401 Unauthorized)"
            logging.error(error_msg)
            raise ValueError(error_msg)
        elif response.status_code == 429:
            error_msg = "Rate limit exceeded (429 Too Many Requests)"
            logging.error(error_msg)
            raise Exception(error_msg)

        response.raise_for_status()

        data = response.json()
        return {
            "text": data["choices"][0]["message"]["content"],
            "tokens": data["usage"]["total_tokens"]
        }
    except Exception as e:
        logging.error(f"OpenRouter API error: {str(e)}")
        raise