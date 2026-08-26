"""
AI-powered student counselling chat.

Talks to the Groq API to provide academic, career, and general
wellbeing support to students via a floating chat widget.

Setup:

    pip install groq
    set/export GROQ_API_KEY=<your key from https://console.groq.com>
"""

import os

from django.conf import settings
from groq import Groq

# Read from the environment (via Django settings / .env file) instead of
# hardcoding a key in source. Set GROQ_API_KEY in your .env file.
GROQ_API_KEY = getattr(settings, "GROQ_API_KEY", "") or os.environ.get("GROQ_API_KEY", "")

DEFAULT_MODEL = os.environ.get("GROQ_MODEL", "openai/gpt-oss-20b")
HISTORY_LIMIT = 20  # how many past messages to include as context
MAX_MESSAGE_LENGTH = 2000

SYSTEM_PROMPT = """You are a warm, supportive student counsellor chatbot on an \
online exam platform. Students may come to you for:

- Academic help: study strategies, exam preparation, understanding subjects,
  managing workload.
- Career guidance: choosing subjects or courses, general career direction.
- General wellbeing support: exam stress, motivation, time management,
  everyday worries about school.

Keep your tone warm, encouraging, and practical. Keep replies fairly short
and conversational, not long lectures. Ask a clarifying question when it
would genuinely help, but don't interrogate the student.

Important boundaries:
- You are an AI assistant, not a licensed counsellor, therapist, or doctor.
  Never diagnose a mental health condition. Never give medical, psychiatric,
  or medication advice.
- If a student expresses thoughts of self-harm, suicide, abuse, or being in
  crisis, respond with care and take it seriously. Gently but clearly
  encourage them to reach out right away to a trusted adult, their campus
  counsellor, or local emergency/crisis services. Do not attempt to handle
  a crisis alone as a chatbot, and do not end the conversation abruptly.
- Do not help with anything that could harm the student or others (for
  example detailed methods of self-harm), even if asked indirectly.
- If you're unsure whether something is serious, treat it as serious and
  encourage professional support rather than guessing.
"""

# Server-side safety net: resources are shown whenever these appear in the
# student's message, regardless of what the AI itself generates. This isn't
# meant to be exhaustive — it's a backstop, not the only line of defense.
CRISIS_KEYWORDS = [
    "suicide", "kill myself", "want to die", "end my life",
    "self harm", "self-harm", "hurt myself", "no reason to live",
    "can't go on", "cant go on",
]

CRISIS_RESOURCES_MESSAGE = (
    "\n\n---\n"
    "**If you're going through something difficult right now, please reach out for support:**\n\n"
    "- **KIRAN Mental Health Helpline (India, 24/7, toll-free):** 1800-599-0019\n"
    "- **iCall (Mon\u2013Sat, 10am\u2013 8pm):** +91 9152987821\n"
    "- A trusted teacher, counsellor, parent, or friend \u2014 right now, if you can.\n\n"
    "If you are in immediate danger, please contact your local emergency services."
)


def contains_crisis_language(text):
    lowered = (text or "").lower()
    return any(keyword in lowered for keyword in CRISIS_KEYWORDS)


class AIChatError(Exception):
    pass


def _get_client():
    if not GROQ_API_KEY or GROQ_API_KEY == "your-key-here":
        raise AIChatError(
            "The counselling chat isn't set up yet. Paste your Groq API key "
            "into the GROQ_API_KEY variable at the top of this file."
        )

    try:
        from groq import Groq
    except ImportError:
        raise AIChatError(
            "The 'groq' package isn't installed on the server. "
            "Run: pip install groq"
        )

    return Groq(api_key=GROQ_API_KEY)


def get_reply(history):
    """
    history: list of {"role": "user"|"assistant", "content": str}, oldest first.
    Returns the assistant's reply text.
    """

    client = _get_client()

    # Trim to the most recent HISTORY_LIMIT messages and prepend the system prompt.
    trimmed_history = history[-HISTORY_LIMIT:]
    messages = [{"role": "system", "content": SYSTEM_PROMPT}] + [
        {"role": msg["role"], "content": msg["content"]} for msg in trimmed_history
    ]

    try:
        response = client.chat.completions.create(
            model=DEFAULT_MODEL,
            max_tokens=600,
            messages=messages,
        )
    except Exception as e:
        raise AIChatError(f"Chat request failed: {e}")

    text = (response.choices[0].message.content or "").strip()

    if not text:
        raise AIChatError("Received an empty response. Please try again.")

    # Safety net: if the student's most recent message contains crisis
    # language, always attach resources — don't rely solely on the model.
    last_user_message = ""
    for msg in reversed(history):
        if msg.get("role") == "user":
            last_user_message = msg.get("content", "")
            break

    if contains_crisis_language(last_user_message) and "1800-599-0019" not in text:
        text += CRISIS_RESOURCES_MESSAGE

    return text