# Rule-Based Interactive Terminal Assistant

A terminal FAQ assistant written with Python 3 standard library modules (`json`, `re`, `pathlib`). It loads greetings and FAQs from `sample_faq (1).json`, normalizes user input, matches intents with keyword and regex checks, tracks conversation state (`greeting` -> `intent` -> `exit`), and handles unknown queries cleanly.

## Files
- `chatbot.py` — CLI loop, normalization, intent matching, fallback, and exit handling
- `sample_faq (1).json` — sample greetings and FAQ dataset
- `README.md` — usage notes

## How to Run
```bash
python chatbot.py