"""
AI-assisted question generation.

A teacher uploads a CSV or PDF containing study material.
This module extracts the text, sends it to Groq,
and generates MCQs which are saved in the Question Bank.

Install:

pip install groq pypdf
"""

import json
import os

from django.conf import settings

from .models import Subject, Question
from groq import Groq

# ----------------------------
# CONFIGURATION
# ----------------------------

# Read from the environment (via Django settings / .env file) instead of
# hardcoding a key in source. Set GROQ_API_KEY in your .env file.
API_KEY = getattr(settings, "GROQ_API_KEY", "") or os.environ.get("GROQ_API_KEY", "")

# Groq-hosted model. Swap for another Groq model name if you prefer
# (e.g. "llama-3.1-8b-instant" for speed, or a larger model for quality).
MODEL_NAME = "openai/gpt-oss-20b"

MAX_CONTENT_CHARS = 15000


class AIGenerationError(Exception):
    pass


# ----------------------------
# GROQ CLIENT
# ----------------------------

def _get_client():
    api_key = getattr(settings, "GROQ_API_KEY", "").strip()

    if not api_key:
        raise AIGenerationError(
            "GROQ_API_KEY is not set. Set it as an environment variable."
        )

    return Groq(api_key=api_key)

# ----------------------------
# JSON CLEANUP
# ----------------------------

def _extract_json(text):
    text = text.strip()

    if text.startswith("```"):
        lines = text.split("\n")
        lines = lines[1:]

        if lines and lines[-1].startswith("```"):
            lines = lines[:-1]

        text = "\n".join(lines).strip()

    return json.loads(text)


# ----------------------------
# PDF
# ----------------------------

def extract_text_from_pdf(file):
    try:
        from pypdf import PdfReader
    except ImportError:
        raise AIGenerationError(
            "Install pypdf:\n\npip install pypdf"
        )

    try:
        reader = PdfReader(file)
        pages = [page.extract_text() or "" for page in reader.pages]
    except Exception as e:
        raise AIGenerationError(str(e))

    text = "\n".join(pages).strip()

    if not text:
        raise AIGenerationError(
            "No readable text found in PDF."
        )

    return text


# ----------------------------
# CSV
# ----------------------------

def extract_text_from_csv(file):

    try:
        text = file.read().decode("utf-8-sig")
    except UnicodeDecodeError:
        raise AIGenerationError(
            "CSV must be UTF-8 encoded."
        )

    text = text.strip()

    if not text:
        raise AIGenerationError(
            "CSV is empty."
        )

    return text


# ----------------------------
# FILE
# ----------------------------

def extract_text_from_file(uploaded_file):

    name = uploaded_file.name.lower()

    if name.endswith(".pdf"):
        return extract_text_from_pdf(uploaded_file)

    if name.endswith(".csv"):
        return extract_text_from_csv(uploaded_file)

    raise AIGenerationError(
        "Upload only PDF or CSV."
    )


# ----------------------------
# GROQ
# ----------------------------

def generate_questions_from_content(
    content,
    subject_name,
    num_questions,
    difficulty,
):

    client = _get_client()

    content = content[:MAX_CONTENT_CHARS]

    prompt = f"""
You are an expert teacher.

Study Material:

{content}

Generate exactly {num_questions} multiple choice questions.

Difficulty: {difficulty}

Return ONLY valid JSON.

Example:

[
  {{
    "question_text": "What is Python?",
    "option_a": "Programming Language",
    "option_b": "Database",
    "option_c": "Operating System",
    "option_d": "Browser",
    "correct_answer": "A",
    "marks": 2
  }}
]

Rules:
- Return ONLY JSON.
- Do NOT use markdown.
- Do NOT explain anything.
- correct_answer must be A, B, C or D.
"""

    try:

        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "system",
                    "content": "You generate MCQ questions and always return valid JSON."
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.5,
            max_tokens=4000,
        )

        # THIS LINE WAS MISSING
        text = response.choices[0].message.content

    except Exception as e:
        raise AIGenerationError(f"Groq Error:\n{e}")

    try:
        parsed = _extract_json(text)

    except Exception:
        raise AIGenerationError(
            "Groq returned invalid JSON.\n\nReturned:\n\n" + text
        )

    if isinstance(parsed, dict):
        if "questions" in parsed:
            parsed = parsed["questions"]
        else:
            for value in parsed.values():
                if isinstance(value, list):
                    parsed = value
                    break

    if not isinstance(parsed, list):
        raise AIGenerationError(
            "Groq did not return a JSON array."
        )

    return parsed

# ----------------------------
# MAIN
# ----------------------------

def process_uploaded_file(
    uploaded_file,
    subject_name,
    num_questions,
    difficulty,
):

    subject_name = subject_name.strip()

    if not subject_name:
        raise AIGenerationError(
            "Subject name required."
        )

    if difficulty not in [
        "Easy",
        "Medium",
        "Hard",
    ]:
        difficulty = "Medium"

    content = extract_text_from_file(uploaded_file)

    generated = generate_questions_from_content(
        content,
        subject_name,
        num_questions,
        difficulty,
    )

    subject, _ = Subject.objects.get_or_create(
        name=subject_name,
        defaults={
            "code": subject_name.upper().replace(" ", "")[:20]
        },
    )

    created = 0

    errors = []

    for q in generated:

        try:

            correct = (
                str(
                    q["correct_answer"]
                )
                .strip()
                .upper()
            )

            if correct not in [
                "A",
                "B",
                "C",
                "D",
            ]:
                raise ValueError("Invalid answer")

            marks = int(q.get("marks", 1))

            if marks < 1:
                marks = 1

            Question.objects.create(
                subject=subject,
                question_text=q["question_text"],
                option_a=q["option_a"],
                option_b=q["option_b"],
                option_c=q["option_c"],
                option_d=q["option_d"],
                correct_answer=correct,
                difficulty=difficulty,
                marks=marks,
            )

            created += 1

        except Exception as e:

            errors.append(str(e))

    return created, errors