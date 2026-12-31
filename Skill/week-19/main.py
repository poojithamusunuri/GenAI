from pathlib import Path

BASE_DIR = Path(__file__).parent
registry = BASE_DIR / "prompt_registry"
(registry / "system").mkdir(parents=True, exist_ok=True)
(registry / "user").mkdir(parents=True, exist_ok=True)

system_v1 = """You are a Python programming teacher.
Explain concepts in simple language.
"""

system_v2 = """You are an expert Python programming teacher.
Provide a definition, real-world example,
Python code, output and interview questions.
"""

(registry / "system/v1.txt").write_text(system_v1, encoding="utf-8")
(registry / "system/v2.txt").write_text(system_v2, encoding="utf-8")

user_v1 = "Explain {topic}."
user_v2 = """Explain {topic} for a beginner
with a practical example.
"""

(registry / "user/v1.txt").write_text(user_v1, encoding="utf-8")
(registry / "user/v2.txt").write_text(user_v2, encoding="utf-8")


def load_prompt(prompt_type, version):
    file_path = registry / prompt_type / f"{version}.txt"
    return file_path.read_text(encoding="utf-8")


topic = input("Enter topic: ").strip()
sv = input("Enter system version (v1/v2): ").strip()
uv = input("Enter user version (v1/v2): ").strip()

system_prompt = load_prompt("system", sv)
user_prompt = load_prompt("user", uv).format(topic=topic)

output_lines = [
    f"Topic: {topic}",
    f"Selected system version: {sv}",
    f"Selected user version: {uv}",
    "",
    "SYSTEM PROMPT:",
    system_prompt.strip(),
    "",
    "USER PROMPT:",
    user_prompt.strip(),
]

report = "\n".join(output_lines) + "\n"
print("\n" + report, end="")

output_file = BASE_DIR / "week19_output.txt"
output_file.write_text(report, encoding="utf-8")
print(f"Saved output to {output_file}")
