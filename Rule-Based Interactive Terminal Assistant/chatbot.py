import json
import re
from pathlib import Path


def load_faq_data(file_path):
    default_data = {
        "greetings": ["hello", "hi", "hey", "good morning", "good afternoon"],
        "faqs": [],
    }
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return default_data
        data.setdefault("greetings", [])
        data.setdefault("faqs", [])
        return data
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return default_data


def normalize_text(text):
    cleaned = text.lower().strip()
    cleaned = re.sub(r"[^a-z0-9\s]", " ", cleaned)
    return re.sub(r"\s+", " ", cleaned).strip()


def is_greeting(normalized, greetings):
    tokens = set(normalized.split())
    for item in greetings:
        phrase = normalize_text(item)
        if not phrase:
            continue
        if " " in phrase:
            if re.search(rf"\b{re.escape(phrase)}\b", normalized):
                return True
        elif phrase in tokens:
            return True
    return False


def match_faq(normalized, faqs):
    stop_words = {
        "what", "are", "your", "how", "do", "i", "my", "when", "will",
        "the", "is", "a", "an", "to", "for", "of", "in", "on", "me", "please"
    }
    query_tokens = [t for t in normalized.split() if t not in stop_words]
    if not query_tokens:
        return None, 0.0

    best_answer = None
    best_score = 0.0

    for item in faqs:
        question = normalize_text(item.get("question", ""))
        answer = item.get("answer", "")
        if not question or not answer:
            continue

        q_tokens = [t for t in question.split() if t not in stop_words]
        if not q_tokens:
            continue

        matches = sum(
            1 for token in query_tokens
            if re.search(rf"\b{re.escape(token)}\b", question)
        )
        score = matches / max(len(query_tokens), 1)

        if ("hour" in normalized or "time" in normalized or "open" in normalized) and "hour" in question:
            score += 0.5
        if ("submit" in normalized or "github" in normalized or "upload" in normalized) and "submit" in question:
            score += 0.5
        if ("certificate" in normalized or "cert" in normalized) and "certificate" in question:
            score += 0.5

        if score > best_score:
            best_score = score
            best_answer = answer

    return best_answer, best_score


def run_chatbot():
    base_dir = Path(__file__).resolve().parent
    candidates = [
        base_dir / "sample_faq (1).json",
        base_dir / "sample_faq.json",
        base_dir / "faq_data.json",
    ]
    data_file = next((p for p in candidates if p.exists()), candidates[0])
    data = load_faq_data(data_file)

    state = "greeting"
    exit_commands = {"bye", "exit", "quit"}

    print("Assistant: Hi! Ask about hours, project submission, or certificates. Type 'exit' to quit.")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nAssistant: Bye, take care.")
            break

        normalized = normalize_text(user_input)
        if not normalized:
            print("Assistant: Please type a question or 'exit' to quit.")
            continue

        if any(cmd in normalized.split() for cmd in exit_commands):
            state = "exit"
            print("Assistant: Goodbye! Let me know if you need anything else.")
            break

        if state == "greeting" and is_greeting(normalized, data["greetings"]):
            state = "intent"
            print("Assistant: Hello! How can I help you with your internship today?")
            continue

        answer, score = match_faq(normalized, data["faqs"])
        if answer and score >= 0.4:
            state = "intent"
            print(f"Assistant: {answer}")
        elif is_greeting(normalized, data["greetings"]):
            state = "intent"
            print("Assistant: Hi again! Ask about operating hours, submission, or certificates.")
        else:
            print("Assistant: I could not match that clearly. Try asking about operating hours, project submission, or certificates.")


if __name__ == "__main__":
    run_chatbot()