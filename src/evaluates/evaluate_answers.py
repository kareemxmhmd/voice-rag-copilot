import json
import time

from src.rag.generator import answer
from src.config import EVAL_PATH

with open(EVAL_PATH, encoding="utf-8") as f:
    data = [d for d in json.load(f) if d["language"] == "en"]

for item in data:
    print(f"\n{item['id']} [{item['user_role']}] {item['query']}")
    print("Expected:", item["ground_truth_answer"])
    print("Got: ", answer(item["query"], item["user_role"]))
    time.sleep(10)