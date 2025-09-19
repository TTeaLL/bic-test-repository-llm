import time
import pandas as pd
import numpy as np
from fastapi import HTTPException, UploadFile
from typing import List
import logging
from .openrouter import generate_completion

logging.basicConfig(filename="server_logs.txt", level=logging.ERROR)


def run_benchmark(prompts: List[str], model: str, runs: int):
    results = []

    for prompt in prompts:
        for i in range(runs):
            try:
                start_time = time.time()
                result = generate_completion(prompt, model, 512)
                latency = time.time() - start_time

                results.append({
                    "prompt": prompt,
                    "model": model,
                    "run": i + 1,
                    "latency_seconds": latency,
                    "tokens_used": result["tokens"]
                })
            except Exception as e:
                logging.error(f"Benchmark error for prompt '{prompt}': {str(e)}")
                continue

    if not results:
        raise HTTPException(status_code=500, detail="All benchmark runs failed")

    df = pd.DataFrame(results)
    df.to_csv("benchmark_results.csv", index=False, encoding='utf-8-sig')

    stats = df.groupby("prompt").agg({
        "latency_seconds": ["mean", "min", "max", "std"],
        "tokens_used": "mean"
    }).round(4)

    stats.columns = ['latency_mean', 'latency_min', 'latency_max', 'latency_std', 'tokens_mean']
    stats = stats.reset_index()

    return stats
