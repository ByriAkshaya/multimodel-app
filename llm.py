import os
import time
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    api_key=os.environ["OPENROUTER_API_KEY"],
    base_url="https://openrouter.ai/api/v1",
)

MODELS = [
    "meta-llama/llama-3.3-70b-instruct",
    "qwen/qwen-2.5-72b-instruct",
    "google/gemma-3-27b-it",
    "deepseek/deepseek-chat",
]

# Price per million tokens (input, output) in USD — verify at openrouter.ai/models
PRICES = {
    "meta-llama/llama-3.3-70b-instruct": {"in": 0.59, "out": 0.79},
    "qwen/qwen-2.5-72b-instruct":        {"in": 0.40, "out": 1.20},
    "google/gemma-3-27b-it":             {"in": 0.10, "out": 0.20},
    "deepseek/deepseek-chat":            {"in": 0.14, "out": 0.28},
}

TIMEOUT = 30


def ask(question, model):
    start = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": question}],
        max_tokens=256,
        timeout=TIMEOUT,
    )
    latency = time.perf_counter() - start

    answer = response.choices[0].message.content
    in_tok = response.usage.prompt_tokens
    out_tok = response.usage.completion_tokens

    prices = PRICES[model]
    cost = (in_tok * prices["in"] + out_tok * prices["out"]) / 1_000_000

    return answer, latency, in_tok, out_tok, cost
