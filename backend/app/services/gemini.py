import json
from uuid import uuid4

import google.generativeai as genai

from app.core.config import settings


class GeminiService:
    def __init__(self) -> None:
        self.enabled = bool(settings.GEMINI_API_KEY)
        if self.enabled:
            genai.configure(api_key=settings.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(settings.GEMINI_MODEL)
        else:
            self.model = None

    async def generate_questions(self, role: str, topics: list[str], difficulty: str, count: int) -> list[dict]:
        if not self.enabled:
            return fallback_questions(role, topics, difficulty, count)

        prompt = (
            "Return strict JSON only. Create interview questions as an array of objects "
            "with question, topic, and difficulty fields. "
            f"Role: {role}. Topics: {topics or ['general']}. Difficulty: {difficulty}. Count: {count}."
        )
        try:
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip()
            if text.startswith("```"):
                lines = text.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                text = "\n".join(lines).strip()
            parsed = json.loads(text)
            items = parsed if isinstance(parsed, list) else parsed.get("questions", [])
            return [
                {
                    "id": str(uuid4()),
                    "question": item["question"],
                    "topic": item.get("topic", "General"),
                    "difficulty": item.get("difficulty", difficulty),
                }
                for item in items[:count]
            ]
        except Exception:
            return fallback_questions(role, topics, difficulty, count)

    async def evaluate_answer(self, question: str, answer: str, topic: str, role: str = "") -> dict:
        if not self.enabled:
            return fallback_evaluation(question, answer, topic, role)

        prompt = (
            "Return strict JSON only. Evaluate this interview answer with a strict, evidence-based rubric. "
            "Do not reward filler, generic claims, or unsupported confidence. "
            "Score bands: 0-20 invalid or irrelevant, 20-40 weak, 40-60 average, 60-80 strong, 80-100 exceptional. "
            "Use category weights: technical_accuracy 30, communication 20, depth 20, tradeoff_awareness 15, role_alignment 15. "
            "Return keys: score integer 0-100, feedback string, strengths array, improvements array, "
            "category_scores object with technical_accuracy, communication, depth, tradeoff_awareness, role_alignment. "
            f"Role: {role or 'Interview Practice'}\nQuestion: {question}\nAnswer: {answer}\nTopic: {topic}"
        )
        try:
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip()
            if text.startswith("```"):
                lines = text.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                text = "\n".join(lines).strip()
            parsed = json.loads(text)
            category_scores = normalize_category_scores(parsed.get("category_scores", {}))
            weighted_score = weighted_category_score(category_scores)
            parsed_score = int(parsed.get("score", weighted_score))
            score = round((weighted_score * 0.7) + (parsed_score * 0.3))
            return {
                "valid": True,
                "score": max(0, min(100, score)),
                "feedback": parsed.get("feedback", "Solid answer with room for more specificity."),
                "strengths": parsed.get("strengths", []),
                "improvements": parsed.get("improvements", []),
                "category_scores": category_scores,
                "topic": topic,
            }
        except Exception:
            return fallback_evaluation(question, answer, topic, role)

    async def enhance_resume_report(self, resume_text: str, role: str, report: dict) -> dict:
        if not self.enabled:
            report["ai_provider"] = "local-ats-engine"
            return report

        prompt = (
            "You are an elite, professional ATS resume optimizer. Your task is to rewrite the provided resume to optimize it for ATS systems and recruiters "
            f"for the target role: '{role}'.\n\n"
            "CRITICAL SECTION PURITY & KEYWORD CONSTRAINTS:\n"
            "- Keep section purity 100% intact. Do NOT leak content or keywords across sections.\n"
            "- Do NOT inject technical skills list, tool lists, or metadata lines (such as 'Developer Tools: ...', 'Languages: ...', or list of skills) into the EXPERIENCE or SUMMARY sections. Experience achievements must only contain professional project/work descriptions starting with strong action verbs.\n"
            "- Skills list (such as 'Languages:', 'Developer Tools:', 'Core CS Concepts:', etc.) must ONLY appear in the TECHNICAL SKILLS section.\n"
            "- Under EXPERIENCE, do NOT append or inject standalone lists of technologies. Only integrate keywords naturally as part of the achievement sentences (e.g., 'Implemented responsive UI components using React and Redux...' is correct; injecting '(Keywords: React, Redux)' or a standalone skills line is strictly forbidden).\n\n"
            "CRITICAL LAYOUT AND FORMATTING CONSTRAINTS:\n"
            "1. Do NOT completely redesign or replace the resume layout. Keep the optimized resume looking visually almost identical to the original.\n"
            "2. Preserve the original section structure, section order, spacing, typography, and left-right alignment.\n"
            "3. Only improve: ATS keywords, bullet point wording, action verbs, quantified impact, recruiter readability, and ATS compatibility.\n"
            "4. Do NOT invent new jobs, companies, degrees, dates, or fake metrics. Keep the candidate's real header (name, contact details, links) exactly as is.\n"
            "5. Preserve all original sections (e.g. SUMMARY, EXPERIENCE, EDUCATION, PROJECTS, TECHNICAL SKILLS, CERTIFICATIONS) in their exact order.\n\n"
            "MARKDOWN & TEXT SPACING RULES (Crucial for the PDF compiler):\n"
            "- Header: Keep the candidate's name on the first line, followed by contact details (phone, email, location, links) on subsequent lines. Do not put any bullets or decorations on these lines.\n"
            "- Section Titles: Keep section titles in UPPERCASE on their own line (e.g. SUMMARY, EXPERIENCE, EDUCATION, PROJECTS, TECHNICAL SKILLS, CERTIFICATIONS).\n"
            "- Multi-Column Left-Right Spacing: For lines representing sub-headers (like Company & Location, Role & Dates, School & Location, Degree & Dates), separate the left-side text (e.g. company, role, school, degree) and the right-side text (e.g. location, dates) with EXACTLY THREE OR MORE SPACES ('   ') so the PDF compiler can render them as perfectly aligned left-right columns.\n"
            "  Example:\n"
            "  Ethara AI   Remote\n"
            "  LLM Post Training Intern   Mar 2026 - Present\n"
            "  Noida Institute of Engineering and Technology   Greater Noida\n"
            "  Bachelor of Technology - CS   2022 - 2026\n"
            "- Bullet Points: Start every achievement bullet point with a bullet symbol followed by a space '• ' (do not use dashes, hyphens, or asterisks). Improve the wording of these bullets to start with a strong action verb, use quantified metrics where possible, and integrate relevant keywords from the job requirements naturally.\n"
            "- Project Formatting: Separate the project name and the technology stack using a vertical bar (' | ') on the header line, followed by bullet points '• ' underneath.\n"
            "  Example:\n"
            "  Employee Performance Predictor | Python, Scikit-learn, FastAPI, React.js\n"
            "- Skills Formatting: Keep skills grouped in Category: Skill1, Skill2 format.\n"
            "  Example:\n"
            "  Languages: C++, Java, SQL\n\n"
            "Return strict JSON only with keys:\n"
            "{\n"
            "  \"optimized_resume\": \"The full reconstructed and optimized resume text satisfying the layout and content constraints above.\",\n"
            "  \"improvement_suggestions\": [\n"
            "    {\"area\": \"Section Name (e.g. Experience)\", \"before\": \"Original phrasing\", \"after\": \"ATS-optimized phrasing\"}\n"
            "  ],\n"
            "  \"recruiter_feedback\": \"Concise and encouraging feedback summarizing how the resume was optimized for the target role.\"\n"
            "}\n\n"
            "Original Resume Text:\n{resume_text[:8000]}"
        )
        try:
            response = await self.model.generate_content_async(prompt)
            text = response.text.strip()
            if text.startswith("```"):
                lines = text.splitlines()
                if lines[0].startswith("```"):
                    lines = lines[1:]
                if lines and lines[-1].startswith("```"):
                    lines = lines[:-1]
                text = "\n".join(lines).strip()
            parsed = json.loads(text)
            report["optimized_resume"] = parsed.get("optimized_resume") or report["optimized_resume"]
            
            # Sanitize suggestions received from Gemini to maintain absolute section purity
            from app.services.ats_engine import sanitize_suggestions
            gemini_sug = parsed.get("improvement_suggestions") or []
            report["improvement_suggestions"] = sanitize_suggestions(gemini_sug, resume_text)
            
            report["recruiter_feedback"] = parsed.get("recruiter_feedback") or report["recruiter_feedback"]
            report["ai_provider"] = "gemini"
        except Exception:
            report["ai_provider"] = "local-ats-engine"
        return report


def fallback_questions(role: str, topics: list[str], difficulty: str, count: int) -> list[dict]:
    topic_pool = topics or ["Role Fundamentals", "System Thinking", "Behavioral"]
    questions = []
    for index in range(count):
        topic = topic_pool[index % len(topic_pool)]
        questions.append(
            {
                "id": str(uuid4()),
                "question": f"For a {role}, explain a strong approach to a {topic.lower()} challenge and the tradeoffs you would consider.",
                "topic": topic,
                "difficulty": difficulty,
            }
        )
    return questions


def normalize_category_scores(raw: dict) -> dict[str, int]:
    categories = {
        "technical_accuracy": 45,
        "communication": 45,
        "depth": 40,
        "tradeoff_awareness": 35,
        "role_alignment": 45,
    }
    for key in categories:
        try:
            categories[key] = max(0, min(100, int(raw.get(key, categories[key]))))
        except Exception:
            continue
    return categories


def weighted_category_score(category_scores: dict[str, int]) -> int:
    weights = {
        "technical_accuracy": 30,
        "communication": 20,
        "depth": 20,
        "tradeoff_awareness": 15,
        "role_alignment": 15,
    }
    total = sum(category_scores[key] * weights[key] for key in weights)
    return round(total / sum(weights.values()))


def fallback_evaluation(question: str, answer: str, topic: str, role: str = "") -> dict:
    words = answer.split()
    lower = answer.lower()
    evidence_hits = sum(1 for marker in ["because", "for example", "measure", "metric", "latency", "risk", "tradeoff", "test", "monitor"] if marker in lower)
    role_hits = sum(1 for token in [topic.lower(), role.lower().split(" ")[0] if role else ""] if token and token in lower)
    category_scores = {
        "technical_accuracy": min(78, 28 + evidence_hits * 8 + role_hits * 6 + min(len(words), 80) // 4),
        "communication": min(82, 34 + (18 if any(mark in answer for mark in ".!?") else 4) + min(len(words), 70) // 5),
        "depth": min(80, 24 + evidence_hits * 9 + min(len(words), 90) // 5),
        "tradeoff_awareness": min(78, 22 + (24 if "tradeoff" in lower or "risk" in lower or "however" in lower else 0) + evidence_hits * 5),
        "role_alignment": min(80, 30 + role_hits * 16 + (10 if topic.lower() in lower else 0)),
    }
    score = weighted_category_score(category_scores)
    return {
        "valid": True,
        "score": score,
        "feedback": "Your answer has enough signal to evaluate. Improve the score by adding specific evidence, clearer tradeoffs, and a concise recommendation tied to the role.",
        "strengths": ["Relevant baseline structure", "Some role or topic alignment"],
        "improvements": ["Add concrete technical evidence", "State tradeoffs and risks explicitly", "Close with a decision or measurable outcome"],
        "category_scores": category_scores,
        "topic": topic,
    }


gemini_service = GeminiService()
