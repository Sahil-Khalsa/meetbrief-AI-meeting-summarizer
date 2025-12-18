# processor.py

import os
from typing import List, Dict, Any

from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
if not api_key:
    raise RuntimeError("OPENAI_API_KEY is not set in environment.")

client = OpenAI(api_key=api_key)


def analyze_meeting(raw_notes: str, model: str = "gpt-4o-mini") -> Dict[str, Any]:
    """
    Takes raw meeting notes/transcript text and returns:
    - summary: str
    - action_items: list[dict] with {owner, task, due, priority}
    - open_questions: list[str]
    - risks: list[str]
    """
    text = raw_notes.strip()
    if not text:
        raise ValueError("Empty meeting notes passed to analyzer.")

    system_prompt = """
You are an assistant that processes messy meeting notes or transcripts.

Given raw notes, you must extract:

1) A concise summary (3–6 bullet points).
2) Clear action items.
3) Open questions / follow-ups.
4) Risks or blockers mentioned.

For action items, structure them with:
- owner: who is responsible (if unclear, use "Unassigned").
- task: what needs to be done.
- due: deadline if mentioned, otherwise "".
- priority: one of ["high", "medium", "low"] based on urgency.

Rules:
- Do not invent owners or deadlines that were not mentioned or strongly implied.
- Rewrite tasks clearly in your own words.
- Keep everything practical and short.
""".strip()

    user_prompt = f"""
Here are the meeting notes/transcript:

\"\"\"{text}\"\"\"

Return ONLY valid JSON with the following structure:

{{
  "summary": [
    "<bullet 1>",
    "<bullet 2>",
    "... (3–6 bullets)"
  ],
  "action_items": [
    {{
      "owner": "<person or 'Unassigned'>",
      "task": "<short description>",
      "due": "<when, or empty string>",
      "priority": "<high|medium|low>"
    }}
  ],
  "open_questions": [
    "<question 1>",
    "<question 2>"
  ],
  "risks": [
    "<risk 1>",
    "<risk 2>"
  ]
}}
""".strip()

    resp = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.2,
    )

    content = resp.choices[0].message.content
    if not content:
        raise RuntimeError("Model returned empty response.")

    import json

    try:
        data = json.loads(content)
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Model did not return valid JSON. Raw: {content[:200]}") from e

    # Basic sanity defaults
    summary = data.get("summary") or []
    action_items = data.get("action_items") or []
    open_questions = data.get("open_questions") or []
    risks = data.get("risks") or []

    # Clean up types a bit
    summary = [str(s).strip() for s in summary if str(s).strip()]
    open_questions = [str(q).strip() for q in open_questions if str(q).strip()]
    risks = [str(r).strip() for r in risks if str(r).strip()]

    cleaned_items: List[Dict[str, str]] = []
    for item in action_items:
        owner = str(item.get("owner", "")).strip() or "Unassigned"
        task = str(item.get("task", "")).strip()
        due = str(item.get("due", "")).strip()
        priority = str(item.get("priority", "")).strip().lower()

        if not task:
            continue

        if priority not in ("high", "medium", "low"):
            priority = "medium"

        cleaned_items.append(
            {"owner": owner, "task": task, "due": due, "priority": priority}
        )

    return {
        "summary": summary,
        "action_items": cleaned_items,
        "open_questions": open_questions,
        "risks": risks,
    }
