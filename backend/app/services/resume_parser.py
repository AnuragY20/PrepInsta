from io import BytesIO

from docx import Document
from PyPDF2 import PdfReader


def extract_text_from_upload(filename: str, content: bytes) -> str:
    suffix = filename.lower().rsplit(".", 1)[-1] if "." in filename else ""
    if suffix == "pdf":
        try:
            import fitz

            document = fitz.open(stream=content, filetype="pdf")
            return "\n".join(page.get_text("text") for page in document)
        except Exception:
            pass
        reader = PdfReader(BytesIO(content))
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    if suffix == "docx":
        document = Document(BytesIO(content))
        return "\n".join(paragraph.text for paragraph in document.paragraphs)
    if suffix in {"txt", "md"}:
        return content.decode("utf-8", errors="ignore")
    return content.decode("utf-8", errors="ignore")


def summarize_resume(text: str) -> dict:
    normalized = " ".join(text.split())
    words = normalized.split()
    skills = []
    skill_markers = [
        "python",
        "react",
        "fastapi",
        "mongodb",
        "sql",
        "aws",
        "docker",
        "typescript",
        "machine learning",
        "data analysis",
    ]
    lowered = normalized.lower()
    for skill in skill_markers:
        if skill in lowered:
            skills.append(skill.title())

    return {
        "summary": normalized[:700] or "Resume text was uploaded but no readable text was detected.",
        "word_count": len(words),
        "skills": skills[:12],
        "recommended_topics": infer_topics(lowered),
    }


def infer_topics(text: str) -> list[str]:
    topics = []
    checks = {
        "System Design": ["architecture", "distributed", "scale", "microservice"],
        "Frontend": ["react", "css", "javascript", "typescript", "ui"],
        "Backend": ["api", "fastapi", "django", "node", "database"],
        "Data Structures": ["algorithm", "leetcode", "graph", "tree"],
        "Cloud": ["aws", "azure", "docker", "kubernetes"],
        "Behavioral": ["leadership", "stakeholder", "mentor", "collaboration"],
    }
    for topic, markers in checks.items():
        if any(marker in text for marker in markers):
            topics.append(topic)
    return topics or ["Behavioral", "Role Fundamentals", "Problem Solving"]
