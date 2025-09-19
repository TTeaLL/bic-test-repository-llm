from fastapi import APIRouter, HTTPException, UploadFile, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import time
import logging
import pandas as pd
from typing import List

from .openrouter import generate_completion

router = APIRouter()
logging.basicConfig(filename="server_logs.txt", level=logging.ERROR)

MODELS = [
    "deepseek/deepseek-chat-v3.1:free",
    "z-ai/glm-4.5-air:free",
    "moonshotai/kimi-k2:free"
]


class GenerateRequest(BaseModel):
    prompt: str
    model: str
    max_tokens: int = 512


@router.get("/models")
async def get_models():
    return MODELS


@router.post("/generate")
async def generate(request: GenerateRequest):
    start_time = time.time()
    try:
        result = generate_completion(
            prompt=request.prompt,
            model=request.model,
            max_tokens=request.max_tokens
        )
        latency = time.time() - start_time

        return {
            "response": result["text"],
            "tokens_used": result["tokens"],
            "latency_seconds": round(latency, 4)
        }
    except Exception as e:
        logging.error(f"Generate error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/benchmark")
async def benchmark(
        prompt_file: UploadFile,
        model: str = Form(...),
        runs: int = Form(5),
        visualize: bool = False
):
    try:
        content = await prompt_file.read()
        prompts = content.decode("utf-8").splitlines()
        prompts = [p.strip() for p in prompts if p.strip()]

        results = []

        for prompt in prompts:
            for i in range(runs):
                start_time = time.time()
                try:
                    result = generate_completion(prompt, model)
                    latency = time.time() - start_time

                    results.append({
                        "prompt": prompt,
                        "run": i + 1,
                        "latency_seconds": round(latency, 4),
                        "tokens_used": result["tokens"]
                    })
                except Exception as e:
                    logging.error(f"Benchmark error for prompt '{prompt}': {str(e)}")
                    continue

        df = pd.DataFrame(results)
        if not df.empty:
            df.to_csv("benchmark_results.csv", index=False, encoding='utf-8-sig')

        if not df.empty:
            stats = {
                "avg_latency": round(df["latency_seconds"].mean(), 4),
                "min_latency": round(df["latency_seconds"].min(), 4),
                "max_latency": round(df["latency_seconds"].max(), 4),
                "std_dev_latency": round(df["latency_seconds"].std(), 4) if len(df) > 1 else 0,
                "avg_tokens": round(df["tokens_used"].mean(), 4),
                "total_runs": len(df)
            }
        else:
            stats = {"error": "No successful runs completed"}

        if visualize and not df.empty:
            html_table = df.to_html(index=False)
            return HTMLResponse(content=html_table)
        else:
            return stats

    except Exception as e:
        logging.error(f"Benchmark error: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))