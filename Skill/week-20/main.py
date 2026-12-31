import os
import json
import time
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ClientError

BASE_PATH = Path(__file__).parent
load_dotenv(BASE_PATH / ".env")

api_key = os.getenv("GEMINI_API_KEY")
model_name = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
if not api_key:
    raise ValueError("Gemini API key not found in .env")

client = genai.Client(api_key=api_key)
print("Gemini API key loaded successfully")
print("Using model:", model_name)

with open(BASE_PATH / "golden_set.json", "r", encoding="utf-8-sig") as file:
    golden_set = json.load(file)
print("Total questions:", len(golden_set))


def zero_shot(question):
    return f"""Answer the following question accurately
in 1-3 sentences.
Question: {question}
"""


def few_shot(question):
    return f"""Answer the following question accurately
in 1-3 sentences.
Example 1:
Question: What is supervised learning?
Answer: Supervised learning is a machine
learning method that uses labelled data.
Example 2:
Question: What is overfitting?
Answer: Overfitting occurs when a model
performs well on training data but poorly
on unseen data.
Question: {question}
Answer:
"""


def role_prompt(question):
    return f"""You are an expert in Generative AI
and Large Language Models.
Answer the following question accurately
in 1-3 sentences.
Question: {question}
"""


def generate_answer(prompt, max_retries=5):
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=0),
            )
            if not response.text:
                raise RuntimeError("Gemini returned no text")
            return response.text.strip()
        except ClientError as exc:
            if exc.code == 429 and attempt < max_retries - 1:
                wait_s = 45 * (attempt + 1)
                print(f"    Rate limited (429). Waiting {wait_s}s before retry...")
                time.sleep(wait_s)
                continue
            raise


def keyword_score(answer, keywords):
    if not keywords:
        return 100.0
    answer_lower = answer.lower()
    matched = sum(1 for kw in keywords if str(kw).lower() in answer_lower)
    return (matched / len(keywords)) * 100.0


techniques = {
    "Zero-shot": zero_shot,
    "Few-shot": few_shot,
    "Role prompting": role_prompt,
}

results = []
detailed_results = []

for name, prompt_function in techniques.items():
    scores = []
    print("\nEvaluating:", name)
    for idx, item in enumerate(golden_set, start=1):
        question = item.get("question", "")
        expected = item.get("expected_answer", "")
        keywords = item.get("keywords", [])
        qid = item.get("id", f"Q{idx}")

        prompt = prompt_function(question)
        answer = generate_answer(prompt)
        score = keyword_score(answer, keywords)
        scores.append(score)

        detailed_results.append({
            "Technique": name,
            "Question ID": qid,
            "Question": question,
            "Expected Answer": expected,
            "Generated Answer": answer,
            "Keyword Score (%)": round(score, 2),
        })
        print(f"  {qid} | Score: {round(score, 2)}")
        time.sleep(4.5)

    avg_score = sum(scores) / len(scores) if scores else 0.0
    results.append({
        "Technique": name,
        "Total Questions": len(golden_set),
        "Full Keyword Matches": sum(s == 100.0 for s in scores),
        "Average Score (%)": round(avg_score, 2),
    })

df = pd.DataFrame(results)
summary_text = "\nPERFORMANCE COMPARISON\n" + df.to_string(index=False) + "\n"
print(summary_text)

(BASE_PATH / "week20_output.txt").write_text(
    f"Model: {model_name}\nTotal questions: {len(golden_set)}\n" + summary_text,
    encoding="utf-8",
)
df.to_csv(BASE_PATH / "prompt_comparison_summary.csv", index=False)
pd.DataFrame(detailed_results).to_csv(
    BASE_PATH / "prompt_evaluation_results.csv",
    index=False,
)

plt.figure(figsize=(8, 5))
plt.bar(
    df["Technique"],
    df["Average Score (%)"],
    color=["royalblue", "seagreen", "mediumpurple"],
)
plt.xlabel("Prompting Techniques")
plt.ylabel("Average Keyword Score (%)")
plt.title("Gemini Prompting Techniques Comparison")
plt.ylim(0, 110)
for i, score in enumerate(df["Average Score (%)"]):
    plt.text(i, score, f"{score:.2f}%", ha="center")
plt.savefig(BASE_PATH / "prompt_comparison.png", dpi=300, bbox_inches="tight")
plt.close()

print("Evaluation completed successfully.")
