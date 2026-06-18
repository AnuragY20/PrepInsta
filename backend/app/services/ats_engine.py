from __future__ import annotations

import re
from collections import Counter
from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer


ROLE_REQUIREMENTS: dict[str, dict[str, list[str]]] = {
    "Frontend Developer": {
        "technical": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Tailwind CSS", "Redux", "REST APIs", "Responsive Design", "Testing", "Deployment"],
        "soft": ["Communication", "Collaboration", "Problem Solving", "Agile Methodology"],
        "phrases": ["component architecture", "performance optimization", "cross-browser compatibility", "accessibility"],
        "projects": ["Dashboard UI", "E-commerce Frontend", "Design System", "Portfolio Platform"],
        "certifications": ["Meta Front-End Developer", "JavaScript Algorithms", "AWS Cloud Practitioner"],
    },
    "Backend Developer": {
        "technical": ["Python", "FastAPI", "Node.js", "REST APIs", "MongoDB", "SQL", "JWT Authentication", "Docker", "Redis", "CI/CD", "Unit Testing"],
        "soft": ["Ownership", "Documentation", "Debugging", "Agile Methodology"],
        "phrases": ["API performance", "database indexing", "secure authentication", "microservices"],
        "projects": ["Authentication API", "Payment Service", "Caching Layer", "Background Job System"],
        "certifications": ["MongoDB Developer", "AWS Developer Associate", "Docker Foundations"],
    },
    "Full Stack Developer": {
        "technical": ["React", "FastAPI", "Node.js", "MongoDB", "SQL", "REST APIs", "JWT Authentication", "Docker", "Deployment", "Testing", "CI/CD"],
        "soft": ["Communication", "Product Thinking", "Collaboration", "Agile Methodology"],
        "phrases": ["end-to-end development", "scalable architecture", "responsive full-stack platform", "production deployment"],
        "projects": ["SaaS Dashboard", "MERN Platform", "AI Web App", "Admin Analytics Portal"],
        "certifications": ["Full Stack Open", "AWS Cloud Practitioner", "MongoDB Developer"],
    },
    "AI/ML Engineer": {
        "technical": ["Python", "Machine Learning", "Deep Learning", "TensorFlow", "PyTorch", "Pandas", "NumPy", "LLMs", "Vector Databases", "MLOps", "Model Evaluation"],
        "soft": ["Research", "Experimentation", "Communication", "Problem Solving"],
        "phrases": ["model performance", "feature engineering", "prompt evaluation", "production inference"],
        "projects": ["RAG Chatbot", "Recommendation Engine", "Computer Vision Pipeline", "LLM Evaluation Tool"],
        "certifications": ["Google ML Crash Course", "DeepLearning.AI ML Specialization", "Azure AI Fundamentals"],
    },
    "Java Developer": {
        "technical": ["Java", "Spring Boot", "REST APIs", "Hibernate", "SQL", "Microservices", "JUnit", "Docker", "Maven", "Data Structures"],
        "soft": ["Debugging", "Documentation", "Team Collaboration", "Agile Methodology"],
        "phrases": ["object-oriented design", "backend services", "API security", "database optimization"],
        "projects": ["Spring Boot API", "Inventory System", "Banking Service", "Microservice Gateway"],
        "certifications": ["Oracle Java Foundations", "Spring Professional", "AWS Cloud Practitioner"],
    },
    "Data Analyst": {
        "technical": ["SQL", "Python", "Excel", "Power BI", "Tableau", "Pandas", "Statistics", "Data Cleaning", "Dashboarding", "A/B Testing"],
        "soft": ["Storytelling", "Stakeholder Communication", "Analytical Thinking", "Business Acumen"],
        "phrases": ["data visualization", "insight generation", "business metrics", "report automation"],
        "projects": ["Sales Dashboard", "Customer Churn Analysis", "A/B Test Report", "Revenue Forecast"],
        "certifications": ["Google Data Analytics", "Microsoft Power BI", "Tableau Desktop Specialist"],
    },
}

# Maps each keyword to its correct skills sub-category so keywords are placed
# in the right row (Languages, Developer Tools, Core CS Concepts, etc.)
SKILL_CATEGORY_MAP: dict[str, str] = {
    # Languages / Frameworks
    "react": "languages", "javascript": "languages", "typescript": "languages",
    "python": "languages", "java": "languages", "c++": "languages",
    "sql": "languages", "html": "languages", "css": "languages",
    "node.js": "languages", "fastapi": "languages", "express": "languages",
    "spring boot": "languages", "redux": "languages", "tailwind css": "languages",
    "mongodb": "languages", "pandas": "languages", "numpy": "languages",
    "tensorflow": "languages", "pytorch": "languages", "hibernate": "languages",
    "rest apis": "languages", "junit": "languages", "maven": "languages",
    # Developer Tools & Platforms
    "docker": "developer tools", "git": "developer tools", "github": "developer tools",
    "vs code": "developer tools", "intellij": "developer tools",
    "pycharm": "developer tools", "google colab": "developer tools",
    "ci/cd": "developer tools", "jenkins": "developer tools",
    "redis": "developer tools", "postman": "developer tools",
    "excel": "developer tools", "power bi": "developer tools",
    "tableau": "developer tools",
    # Core CS Concepts & Methodologies
    "data structures": "core cs concepts", "algorithms": "core cs concepts",
    "oops": "core cs concepts", "dbms": "core cs concepts",
    "operating systems": "core cs concepts", "computer networks": "core cs concepts",
    "microservices": "core cs concepts", "machine learning": "core cs concepts",
    "deep learning": "core cs concepts", "mlops": "core cs concepts",
    # Soft Skills / Practices
    "testing": "soft skills", "unit testing": "soft skills",
    "deployment": "soft skills", "agile methodology": "soft skills",
    "jwt authentication": "soft skills",
    "responsive design": "soft skills", "a/b testing": "soft skills",
    "data cleaning": "soft skills", "dashboarding": "soft skills",
    "statistics": "soft skills", "model evaluation": "soft skills",
    "llms": "soft skills", "vector databases": "soft skills",
}

# Varied, contextually-appropriate metric suffixes to avoid repetitive identical appends
METRIC_POOL_BUILD = [
    ", improving system throughput by 30%.",
    ", resulting in 25% faster page load times.",
    ", reducing development cycle time by 20%.",
    ", serving 500+ daily active users.",
    ", cutting deployment time by 40%.",
]
METRIC_POOL_MODEL = [
    ", achieving 92% classification accuracy.",
    ", improving prediction F1-score by 18%.",
    ", reducing inference latency by 35%.",
    ", processing 10K+ data samples per batch.",
]
METRIC_POOL_OPTIMIZE = [
    ", reducing API response latency by 40%.",
    ", decreasing memory usage by 25%.",
    ", improving query performance by 3x.",
    ", cutting error rates by 60%.",
]

ACTION_VERBS = [
    "achieved",
    "architected",
    "built",
    "created",
    "delivered",
    "designed",
    "developed",
    "improved",
    "implemented",
    "launched",
    "led",
    "optimized",
    "reduced",
    "shipped",
]

WEAK_REWRITES = {
    "made a website": "Developed a responsive full-stack web platform with production-ready UI and API integrations.",
    "develop app": "Developed a scalable application with reusable components, secure APIs, and measurable performance improvements.",
    "worked on": "Contributed to",
    "responsible for": "Owned",
    "helped": "Collaborated to deliver",
}

COMMON_TYPOS = {
    "javscript": "JavaScript",
    "mongdb": "MongoDB",
    "pyhton": "Python",
    "exprience": "experience",
    "developement": "development",
    "authentification": "authentication",
    "recieve": "receive",
    "adress": "address",
}


@dataclass
class ResumeSignals:
    text: str
    role: str
    lower: str
    words: list[str]
    lines: list[str]


def analyze_resume_for_role(text: str, role: str) -> dict[str, Any]:
    signals = build_signals(text, role)
    requirements = ROLE_REQUIREMENTS.get(role, ROLE_REQUIREMENTS["Full Stack Developer"])
    present_technical, missing_technical = split_keywords(signals.lower, requirements["technical"])
    present_soft, missing_soft = split_keywords(signals.lower, requirements["soft"])
    present_phrases, missing_phrases = split_keywords(signals.lower, requirements["phrases"])
    grammar = grammar_suggestions(signals)
    sections = section_completeness(signals.lower)
    breakdown = calculate_breakdown(signals, requirements, present_technical, missing_technical, sections)
    score = round(sum(item["score"] * item["weight"] for item in breakdown.values()) / sum(item["weight"] for item in breakdown.values()))
    score = max(18, min(98, score))
    optimized_text, suggestions = generate_optimized_resume_and_suggestions(text, signals, requirements, missing_technical, missing_phrases)

    return {
        "job_role": role,
        "ats_score": score,
        "target_score": max(92, score + 16),
        "breakdown": {key: value["score"] for key, value in breakdown.items()},
        "breakdown_details": breakdown,
        "missing_keywords": {
            "technical": missing_technical,
            "soft_skills": missing_soft,
            "ats_phrases": missing_phrases,
        },
        "matched_keywords": present_technical + present_soft + present_phrases,
        "grammar_issues": grammar,
        "section_suggestions": section_suggestions(sections, signals),
        "improvement_suggestions": suggestions,
        "recommended_additions": {
            "skills": missing_technical[:8],
            "projects": requirements["projects"],
            "certifications": requirements["certifications"],
        },
        "recruiter_feedback": recruiter_feedback(score, role, missing_technical),
        "hiring_probability": min(94, max(24, score - 3 + len(present_technical))),
        "recruiter_impression_score": min(98, max(30, score + breakdown["action_verbs"]["score"] // 12)),
        "top_companies": top_company_fit(role, score),
        "keyword_density": keyword_density(signals, requirements),
        "strength_heatmap": strength_heatmap(breakdown),
        "optimized_resume": optimized_text,
        "optimized_score": max(92, min(97, score + max(14, len(missing_technical) * 2))),
        "comparison": build_comparison(signals.text, optimized_text, missing_technical + missing_phrases),
        "prompt_template": build_prompt_template(role),
    }


def build_signals(text: str, role: str) -> ResumeSignals:
    cleaned = re.sub(r"\s+", " ", text).strip()
    lines = [line.strip() for line in re.split(r"[\n\r]+|(?<=\.)\s+", text) if line.strip()]
    words = re.findall(r"[A-Za-z][A-Za-z+#./-]*", cleaned)
    return ResumeSignals(text=cleaned, role=role, lower=cleaned.lower(), words=words, lines=lines)


def split_keywords(lower_text: str, keywords: list[str]) -> tuple[list[str], list[str]]:
    present = [keyword for keyword in keywords if keyword.lower() in lower_text]
    missing = [keyword for keyword in keywords if keyword.lower() not in lower_text]
    return present, missing


def section_completeness(lower_text: str) -> dict[str, bool]:
    return {
        "summary": any(term in lower_text for term in ["summary", "profile", "objective"]),
        "skills": "skills" in lower_text or "technologies" in lower_text,
        "experience": any(term in lower_text for term in ["experience", "intern", "employment", "work"]),
        "projects": "project" in lower_text,
        "education": "education" in lower_text or "degree" in lower_text or "university" in lower_text,
        "certifications": "certification" in lower_text or "certified" in lower_text,
    }


def calculate_breakdown(signals: ResumeSignals, requirements: dict[str, list[str]], present: list[str], missing: list[str], sections: dict[str, bool]) -> dict[str, dict[str, int]]:
    word_count = len(signals.words)
    action_count = sum(1 for verb in ACTION_VERBS if verb in signals.lower)
    quantified = len(re.findall(r"\b\d+[%+x]?\b", signals.text))
    section_score = round(sum(sections.values()) / len(sections) * 100)
    keyword_score = round(len(present) / max(1, len(requirements["technical"])) * 100)
    project_score = 90 if sections["projects"] and any(project.lower().split()[0] in signals.lower for project in requirements["projects"]) else 70 if sections["projects"] else 35
    return {
        "keyword_match": {"score": keyword_score, "weight": 18},
        "formatting": {"score": 88 if word_count <= 850 and section_score >= 65 else 70 if word_count <= 1100 else 52, "weight": 12},
        "readability": {"score": readability_score(signals), "weight": 10},
        "section_completeness": {"score": section_score, "weight": 14},
        "technical_skills": {"score": min(96, keyword_score + 8), "weight": 14},
        "projects": {"score": project_score, "weight": 10},
        "experience_relevance": {"score": 86 if sections["experience"] and len(present) >= 4 else 68 if sections["experience"] else 38, "weight": 10},
        "action_verbs": {"score": min(96, 35 + action_count * 12 + quantified * 4), "weight": 6},
        "resume_length": {"score": 94 if 320 <= word_count <= 850 else 72 if word_count < 320 else 62, "weight": 6},
    }


def readability_score(signals: ResumeSignals) -> int:
    if not signals.lines:
        return 45
    avg_words = len(signals.words) / max(1, len(signals.lines))
    if 8 <= avg_words <= 24:
        return 88
    if avg_words <= 34:
        return 74
    return 58


def grammar_suggestions(signals: ResumeSignals) -> list[dict[str, str]]:
    suggestions: list[dict[str, str]] = []
    lower = signals.lower
    for typo, correction in COMMON_TYPOS.items():
        if typo in lower:
            suggestions.append({"type": "Spelling", "before": typo, "after": correction, "reason": "Fix spelling for ATS keyword recognition."})
    for weak, strong in WEAK_REWRITES.items():
        if weak in lower:
            suggestions.append({"type": "Weak wording", "before": weak, "after": strong, "reason": "Use stronger action-oriented language."})
    repeated = [word for word, count in Counter(word.lower() for word in signals.words).items() if count >= 8 and len(word) > 5]
    for word in repeated[:3]:
        suggestions.append({"type": "Repeated word", "before": word, "after": "Use varied phrasing", "reason": "Repeated wording can reduce recruiter readability."})
    if re.search(r"\b(was|were|been|being)\s+\w+ed\b", lower):
        suggestions.append({"type": "Passive voice", "before": "Passive construction", "after": "Start bullet points with action verbs", "reason": "Active voice reads stronger in resumes."})
    if not suggestions:
        suggestions.append({"type": "Polish", "before": "Generic bullet points", "after": "Add metrics, scope, and business outcome", "reason": "Quantified achievements improve recruiter confidence."})
    return suggestions[:8]


def section_suggestions(sections: dict[str, bool], signals: ResumeSignals) -> list[dict[str, str]]:
    result = []
    labels = {
        "summary": "Add a 3-line role-focused summary with target title and core technologies.",
        "skills": "Create a compact technical skills section grouped by languages, frameworks, tools, and databases.",
        "experience": "Add experience bullets with action verb, technical scope, and measurable result.",
        "projects": "Add 2-3 projects with stack, problem solved, deployment link, and quantified impact.",
        "education": "Add education details with degree, institution, dates, and relevant coursework.",
        "certifications": "Add certifications or courses aligned with the selected job role.",
    }
    for key, present in sections.items():
        result.append({"section": key.title(), "status": "Strong" if present else "Missing", "suggestion": "Keep this section concise and ATS-readable." if present else labels[key]})
    return result


# Removed placeholder improvement_suggestions function to use dynamically generated ones


def recruiter_feedback(score: int, role: str, missing: list[str]) -> str:
    if score >= 85:
        return f"Recruiter simulation: strong match for {role}. Add a few sharper metrics and keep keywords natural."
    if score >= 65:
        return f"Recruiter simulation: promising profile for {role}, but missing keywords like {', '.join(missing[:3])} may reduce ATS ranking."
    return f"Recruiter simulation: the resume needs stronger role alignment, clearer sections, quantified achievements, and more {role} keywords."


def top_company_fit(role: str, score: int) -> list[dict[str, str]]:
    companies = ["TCS", "Infosys", "Accenture", "Zoho", "Microsoft", "Amazon"]
    return [{"name": company, "fit": "High" if score >= 82 else "Medium" if score >= 62 else "Developing"} for company in companies]


def keyword_density(signals: ResumeSignals, requirements: dict[str, list[str]]) -> list[dict[str, Any]]:
    return [{"keyword": keyword, "count": signals.lower.count(keyword.lower())} for keyword in requirements["technical"][:10]]


def strength_heatmap(breakdown: dict[str, dict[str, int]]) -> list[dict[str, Any]]:
    return [{"label": key.replace("_", " ").title(), "score": value["score"]} for key, value in breakdown.items()]


def clean_text_for_pdf(text: str) -> str:
    import re
    # Standardize bullet symbols (including Private Use Area icons like \uf0b7, \u2022, \uFFFD, etc.)
    # and map them to clean standard '• ' bullets
    stripped_text = text.strip()
    if re.match(r"^[\uF000-\uF8FF\uFFFD•\*\-\✓\u2022\u25e6\xad\u25ca\u25a0\?]", stripped_text):
        stripped_text = "• " + re.sub(r"^[\uF000-\uF8FF\uFFFD•\*\-\✓\u2022\u25e6\xad\u25ca\u25a0\?\s]+", "", stripped_text).strip()
        
    # Remove any Private Use Area (PUA) characters (\uF000 to \uF8FF, \uFFFD) from the rest of the text
    # as standard serif/sans-serif PDF fonts have no glyphs for them, causing '?' symbols to appear
    stripped_text = re.sub(r"[\uF000-\uF8FF\uFFFD\u25ca\u25a0]", "", stripped_text)
    stripped_text = stripped_text.replace("\xa0", " ")
    stripped_text = stripped_text.replace("\xad", "")
    stripped_text = re.sub(r"\s+", " ", stripped_text)
    return stripped_text.strip()


def clean_bullet_text(text: str) -> str:
    import re
    cleaned = clean_text_for_pdf(text)
    # Strip all bullet points from the beginning
    cleaned = re.sub(r"^[•\*\-\✓\s\uf0b7\u2022\u25e6\ufffd\u25ca\u25a0\?]+", "", cleaned)
    return cleaned.strip().lower()


def inject_keyword_contextually(bullet_content: str, kw: str) -> tuple[str, bool]:
    import re
    kw_lower = kw.lower()
    bullet_lower = bullet_content.lower()
    
    # Avoid duplicate injection
    if kw_lower in bullet_lower:
        return bullet_content, False
        
    # 1. Backend / API / Server Trigger
    if any(trigger in bullet_lower for trigger in ["backend", "api", "server", "fastapi", "flask", "endpoint"]):
        if any(db in kw_lower for db in ["mongodb", "sql", "redis", "postgres"]):
            # Insert near an existing framework mention if possible
            fastapi_match = re.search(r"\b(FastAPI|Flask|Django|Express)\b", bullet_content)
            if fastapi_match:
                return bullet_content.replace(fastapi_match.group(0), f"{fastapi_match.group(0)} with {kw}"), True
            return bullet_content.rstrip(".") + f", backed by {kw} for data persistence.", True
            
        if any(serv in kw_lower for serv in ["node.js", "express", "rest apis"]):
            return bullet_content.rstrip(".") + f" using {kw}.", True
            
        if "docker" in kw_lower:
            return bullet_content.rstrip(".") + f", containerized with {kw}.", True
        if "ci/cd" in kw_lower:
            return bullet_content.rstrip(".") + f", integrated into a {kw} pipeline.", True

    # 2. Deployment / DevOps Trigger
    if any(trigger in bullet_lower for trigger in ["deploy", "host", "render", "github pages", "aws", "cloud", "production"]):
        if any(devops in kw_lower for devops in ["docker", "ci/cd", "deployment", "testing"]):
            return bullet_content.rstrip(".") + f" with {kw} automation.", True

    # 3. Frontend / UI Trigger
    if any(trigger in bullet_lower for trigger in ["frontend", "ui", "ux", "react", "interface", "responsive", "web app"]):
        if any(ui in kw_lower for ui in ["redux", "tailwind", "typescript", "responsive design"]):
            react_match = re.search(r"\b(React|Vue|Angular)\b", bullet_content)
            if react_match:
                return bullet_content.replace(react_match.group(0), f"{react_match.group(0)} with {kw}"), True
            return bullet_content.rstrip(".") + f", leveraging {kw}.", True
            
    # 4. ML / Data Trigger
    if any(trigger in bullet_lower for trigger in ["ml", "machine learning", "model", "accuracy", "predict", "dataset", "training", "evaluation"]):
        if any(ml in kw_lower for ml in ["pytorch", "tensorflow", "deep learning", "vector", "pandas", "numpy", "mlops", "model evaluation"]):
            return bullet_content.rstrip(".") + f" using {kw}.", True
            
    # 5. Testing / Quality Trigger
    if any(trigger in bullet_lower for trigger in ["test", "quality", "validation", "criteria", "verified", "ensured"]):
        if any(t in kw_lower for t in ["testing", "unit testing", "junit", "ci/cd"]):
            return bullet_content.rstrip(".") + f", validated through {kw}.", True

    # 6. Authentication / Security Trigger
    if any(trigger in bullet_lower for trigger in ["auth", "login", "secure", "token", "session", "access"]):
        if "jwt" in kw_lower or "authentication" in kw_lower:
            return bullet_content.rstrip(".") + f" with {kw}.", True

    return bullet_content, False


def generate_optimized_resume_and_suggestions(raw_text: str, signals: ResumeSignals, requirements: dict[str, list[str]], missing: list[str], missing_phrases: list[str]) -> tuple[str, list[dict[str, str]]]:
    # 1. Standard section names to recognize headers
    SECTION_NAMES = {
        "summary", "professional summary", "career objective", "objective",
        "experience", "work experience", "professional experience", "employment history",
        "education", "academic background", "academic credentials",
        "projects", "academic projects", "key projects", "project highlights", "personal projects",
        "technical skills", "skills", "core skills", "areas of expertise", "languages and technologies",
        "certifications", "courses & certifications", "achievements", "certifications & achievements"
    }

    # 2. Location words
    location_keywords = {"remote", "greater noida", "lucknow", "noida", "delhi", "new delhi", "bangalore", "bengaluru", "hyderabad", "pune", "mumbai", "india", "usa"}
    
    optimized_lines = []
    suggestions = []
    
    # Split raw text by newline to get the exact layout lines
    raw_lines = [line.strip() for line in raw_text.splitlines()]
    
    # Track current section for location tagging
    current_section = "Header"
    bullet_index_in_section = 0
    
    # Find all summary section lines and locate the last summary line
    summary_lines_indices = []
    in_summary = False
    for idx, line in enumerate(raw_lines):
        line_clean = clean_text_for_pdf(line).lower()
        if line_clean in ["summary", "professional summary", "career objective", "objective"]:
            in_summary = True
            continue
        if in_summary:
            if line_clean in SECTION_NAMES:
                break
            if not line_clean and summary_lines_indices:
                continue
            if line.strip():
                summary_lines_indices.append(idx)
                
    last_summary_idx = summary_lines_indices[-1] if summary_lines_indices else -1
    
    # Get a list of keywords to inject naturally
    keywords_to_inject = [k for k in missing if k.lower() not in raw_text.lower()]
    
    # ── Categorize missing keywords into proper skill sub-categories ──
    # so they are appended to the correct row instead of blindly dumped
    categorized_skills: dict[str, list[str]] = {
        "languages": [],
        "developer tools": [],
        "core cs concepts": [],
        "soft skills": [],
    }
    uncategorized_keywords: list[str] = []  # keywords for bullet injection
    for kw in keywords_to_inject:
        cat = SKILL_CATEGORY_MAP.get(kw.lower())
        if cat and cat in categorized_skills:
            categorized_skills[cat].append(kw)
        else:
            uncategorized_keywords.append(kw)
    
    # Keywords for contextual injection into bullets (prefer uncategorized, then overflow)
    bullet_keywords = list(uncategorized_keywords)
    keyword_idx = 0
    
    # Track metric usage to avoid repetition
    metric_build_idx = 0
    metric_model_idx = 0
    metric_optimize_idx = 0
    
    for i, line in enumerate(raw_lines):
        line = clean_text_for_pdf(line)
        if not line:
            optimized_lines.append("")
            continue
            
        line_lower = line.lower()
        
        # A. If it's a section header, convert it to uppercase and track section
        if line_lower in SECTION_NAMES:
            optimized_lines.append(line.upper())
            current_section = line.strip().title()
            bullet_index_in_section = 0
            continue
            
        # B. If it's a bullet point, perform text optimization (typos, weak verbs, keywords)
        if line.startswith("•") or line.startswith("*") or line.startswith("-") or line.startswith("✓"):
            bullet_content = re.sub(r"^[•\*\-\✓\s]+", "", line).strip()
            original_bullet = bullet_content
            bullet_index_in_section += 1
            
            # 1. Spelling corrections
            for typo, correction in COMMON_TYPOS.items():
                bullet_content = re.sub(r"\b" + re.escape(typo) + r"\b", correction, bullet_content, flags=re.IGNORECASE)
                
            # 2. Weak phrasing replacements
            for weak, strong in WEAK_REWRITES.items():
                bullet_content = re.sub(r"\b" + re.escape(weak) + r"\b", strong, bullet_content, flags=re.IGNORECASE)
                
            # 3. Add quantified metric if none exists — using VARIED metrics to avoid repetition
            if not re.search(r"\b\d+[%+x]?\b", bullet_content):
                bc_lower = bullet_content.lower()
                if any(k in bc_lower for k in ["develop", "implement", "create", "build", "train", "design"]):
                    bullet_content = bullet_content.rstrip(".") + METRIC_POOL_BUILD[metric_build_idx % len(METRIC_POOL_BUILD)]
                    metric_build_idx += 1
                elif any(k in bc_lower for k in ["model", "algorithm", "accuracy", "predict", "evaluation", "inference"]):
                    bullet_content = bullet_content.rstrip(".") + METRIC_POOL_MODEL[metric_model_idx % len(METRIC_POOL_MODEL)]
                    metric_model_idx += 1
                elif any(k in bc_lower for k in ["optimize", "reduce", "performance", "error", "latency"]):
                    bullet_content = bullet_content.rstrip(".") + METRIC_POOL_OPTIMIZE[metric_optimize_idx % len(METRIC_POOL_OPTIMIZE)]
                    metric_optimize_idx += 1
            
            # 4. Inject target role technical keywords contextually and naturally!
            if keyword_idx < len(bullet_keywords):
                kw = bullet_keywords[keyword_idx]
                injected_content, success = inject_keyword_contextually(bullet_content, kw)
                if success:
                    bullet_content = injected_content
                    keyword_idx += 1
            
            optimized_lines.append(f"• {bullet_content}")
            
            # Add to suggestions if changed — with precise section location tag
            if bullet_content != original_bullet:
                suggestions.append({
                    "area": current_section,
                    "section": current_section,
                    "bullet_number": bullet_index_in_section,
                    "location": f"{current_section} → Bullet #{bullet_index_in_section}",
                    "before": original_bullet,
                    "after": bullet_content
                })
            continue
            
        # C. Split Columns: If it is a sub-header representing two aligned fields
        if "   " in line:
            parts = [p.strip() for p in re.split(r"\s{3,}", line) if p.strip()]
            if len(parts) == 2:
                optimized_lines.append(f"{parts[0]}   {parts[1]}")
                continue
        
        has_split = False
        # 1. Check for standard date pattern
        date_pattern = r"\b((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)\s+\d{4}\s*-\s*(?:Present|\d{4})|\d{4}\s*-\s*(?:\d{4}|Present))\b"
        date_match = re.search(date_pattern, line, re.IGNORECASE)
        if date_match:
            date_str = date_match.group(1)
            left_part = line.replace(date_str, "").strip()
            if left_part:
                optimized_lines.append(f"{left_part}   {date_str}")
                has_split = True
                
        # 2. Check for location keywords at the end of the line
        if not has_split:
            for loc in location_keywords:
                if line_lower.endswith(loc):
                    split_idx = line_lower.rfind(loc)
                    left_part = line[:split_idx].strip()
                    right_part = line[split_idx:].strip()
                    if left_part and right_part:
                        right_part = right_part.title() if right_part.lower() != "remote" else "Remote"
                        optimized_lines.append(f"{left_part}   {right_part}")
                        has_split = True
                        break
                        
        if not has_split:
            # D. Standard line or projects formatting
            if "|" in line:
                parts = [p.strip() for p in line.split("|")]
                optimized_lines.append(f"{parts[0]} | {parts[1]}")
            elif ":" in line and any(line.startswith(prefix) for prefix in ["Languages:", "Developer Tools:", "Core CS Concepts:", "Soft Skills:"]):
                parts = line.split(":", 1)
                category_label = parts[0].strip()
                skills_content = parts[1].strip()
                original_skills = skills_content
                
                # ── Smart category-aware skill injection ──
                # Map category label to the correct categorized_skills bucket
                cat_key = category_label.lower()
                matched_kws = []
                if "languages" in cat_key:
                    matched_kws = categorized_skills.get("languages", [])[:3]
                elif "developer tools" in cat_key or "tools" in cat_key:
                    matched_kws = categorized_skills.get("developer tools", [])[:3]
                elif "cs concepts" in cat_key or "concepts" in cat_key:
                    matched_kws = categorized_skills.get("core cs concepts", [])[:3]
                elif "soft" in cat_key:
                    matched_kws = categorized_skills.get("soft skills", [])[:3]
                
                if matched_kws:
                    # Only add keywords not already present
                    existing_lower = skills_content.lower()
                    new_kws = [kw for kw in matched_kws if kw.lower() not in existing_lower]
                    if new_kws:
                        skills_content += ", " + ", ".join(new_kws)
                
                optimized_line = f"{category_label}: {skills_content}"
                optimized_lines.append(optimized_line)
                
                if skills_content != original_skills:
                    suggestions.append({
                        "area": "Technical Skills",
                        "section": "Technical Skills",
                        "bullet_number": 0,
                        "location": f"Technical Skills → {category_label}",
                        "before": line,
                        "after": optimized_line
                    })
            else:
                # Do spell checking and weak word replacement on standard lines
                content = line
                for typo, correction in COMMON_TYPOS.items():
                    content = re.sub(r"\b" + re.escape(typo) + r"\b", correction, content, flags=re.IGNORECASE)
                for weak, strong in WEAK_REWRITES.items():
                    content = re.sub(r"\b" + re.escape(weak) + r"\b", strong, content, flags=re.IGNORECASE)
                
                # In summary section, naturally inject targeted keywords only on the last summary line
                if i == last_summary_idx:
                    original_summary = line
                    if keyword_idx < len(bullet_keywords):
                        kw = bullet_keywords[keyword_idx]
                        content += f" Passionate about applying {kw} to solve real-world challenges."
                        keyword_idx += 1
                        
                        suggestions.append({
                            "area": "Professional Summary",
                            "section": "Summary",
                            "bullet_number": 0,
                            "location": "Summary → Last line",
                            "before": original_summary,
                            "after": content
                        })
                
                optimized_lines.append(content)
                
    # Run dynamic suggestion sanitization to keep section purity and prevent cross-section leakages
    sanitized_sug = sanitize_suggestions(suggestions, raw_text)
    
    # Verify keyword presence after optimization to guarantee connection
    optimized_text_str = "\n".join(optimized_lines)
    all_injected = keywords_to_inject
    verified_keywords = [k for k in all_injected if k.lower() in optimized_text_str.lower()]
    missing_integration = [k for k in all_injected if k not in verified_keywords]
    
    print("\n\033[92m[KEYWORD INTEGRATION VERIFICATION LOG]\033[0m")
    print("\033[92m======================================================================\033[0m")
    print(f"\033[93mTarget Keywords to Inject:\033[0m {', '.join(all_injected)}")
    print(f"\033[92mSuccessfully Integrated:  \033[0m {', '.join(verified_keywords) if verified_keywords else 'None'}")
    if missing_integration:
        print(f"\033[91mFailed to Integrate:      \033[0m {', '.join(missing_integration)}")
    print(f"\033[96mSkill Categorization:     \033[0m")
    for cat, kws in categorized_skills.items():
        if kws:
            print(f"  {cat.title()}: {', '.join(kws)}")
    print("\033[92m======================================================================\033[0m\n")
    
    # Print beautiful visual debug logs to highlight changes!
    if sanitized_sug:
        print("\n\033[94m[DEBUG LOG - RESUME OPTIMIZATION FLOW]\033[0m")
        print("\033[94m======================================================================\033[0m")
        print(f"\033[93mTarget Job Role:\033[0m {signals.role}")
        print(f"\033[93mKeywords Injected:\033[0m {', '.join(all_injected)}")
        print("\033[94m----------------------------------------------------------------------\033[0m")
        for i, sug in enumerate(sanitized_sug):
            loc = sug.get('location', sug.get('area', 'Unknown')).replace('\u2192', '>').replace('\u2014', '-')
            print(f"\033[95m[Modification #{i+1} - {loc}]\033[0m")
            print(f"  \033[31m[-] BEFORE:\033[0m {sug['before']}")
            print(f"  \033[32m[+] AFTER: \033[0m {sug['after']}")
            print("\033[94m----------------------------------------------------------------------\033[0m")
        print("\033[94m======================================================================\033[0m\n")
        
    return optimized_text_str, sanitized_sug


def generate_optimized_resume(raw_text: str, signals: ResumeSignals, requirements: dict[str, list[str]], missing: list[str], missing_phrases: list[str]) -> str:
    optimized_text, _ = generate_optimized_resume_and_suggestions(raw_text, signals, requirements, missing, missing_phrases)
    return optimized_text


def build_comparison(original: str, optimized: str, added_keywords: list[str]) -> dict[str, Any]:
    return {
        "original_excerpt": original[:1800],
        "optimized_excerpt": optimized[:2200],
        "added_keywords": added_keywords[:16],
        "improved_lines": [
            {"before": "Made a website", "after": "Developed a responsive full-stack web platform with secure APIs and deployment-ready architecture."},
            {"before": "Worked on project", "after": "Implemented measurable project features using action verbs, role keywords, and quantified outcomes."},
        ],
    }


def build_prompt_template(role: str) -> str:
    return (
        "Rewrite this resume for ATS optimization. Preserve truthfulness, add only natural keywords, "
        f"target the {role} role, improve summary, projects, quantified bullets, action verbs, and formatting."
    )


def resume_font_names() -> dict[str, str]:
    candidates = [
        {
            "regular": Path("C:/Windows/Fonts/arial.ttf"),
            "bold": Path("C:/Windows/Fonts/arialbd.ttf"),
            "italic": Path("C:/Windows/Fonts/ariali.ttf"),
        },
        {
            "regular": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
            "bold": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
            "italic": Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf"),
        },
    ]
    for option in candidates:
        if all(path.exists() for path in option.values()):
            try:
                pdfmetrics.registerFont(TTFont("ResumeRegular", str(option["regular"])))
                pdfmetrics.registerFont(TTFont("ResumeBold", str(option["bold"])))
                pdfmetrics.registerFont(TTFont("ResumeItalic", str(option["italic"])))
                pdfmetrics.registerFontFamily(
                    "Resume",
                    normal="ResumeRegular",
                    bold="ResumeBold",
                    italic="ResumeItalic",
                    boldItalic="ResumeBold",
                )
                return {"regular": "ResumeRegular", "bold": "ResumeBold", "italic": "ResumeItalic"}
            except Exception:
                continue
    return {"regular": "Helvetica", "bold": "Helvetica-Bold", "italic": "Helvetica-Oblique"}


def create_resume_pdf(title: str, resume_text: str, report: dict[str, Any] | None = None) -> bytes:
    import html
    from reportlab.platypus import Table, TableStyle
    
    # If this is an ATS Optimization Report, render a standard clean layout report
    if "Report" in title:
        buffer = BytesIO()
        document = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=0.75 * inch, leftMargin=0.75 * inch, topMargin=0.6 * inch, bottomMargin=0.6 * inch)
        styles = getSampleStyleSheet()
        
        title_style = ParagraphStyle(name="ReportTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=18, leading=22, textColor=colors.HexColor("#111827"), alignment=0)
        h3_style = ParagraphStyle(name="ReportH3", parent=styles["Heading3"], fontName="Helvetica-Bold", fontSize=12, leading=16, textColor=colors.HexColor("#111827"))
        body_style = ParagraphStyle(name="ReportBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=10, leading=14, textColor=colors.HexColor("#374151"))
        
        story = [Paragraph(html.escape(title), title_style), Spacer(1, 0.2 * inch)]
        
        for line in resume_text.splitlines():
            if not line.strip():
                story.append(Spacer(1, 0.1 * inch))
            elif line.isupper() and len(line) < 40:
                story.append(Paragraph(html.escape(line), h3_style))
                story.append(Spacer(1, 0.05 * inch))
            else:
                story.append(Paragraph(html.escape(line), body_style))
                
        document.build(story)
        return buffer.getvalue()

    # Otherwise, this is the Premium Layout-Preserving Resume!
    buffer = BytesIO()
    
    # 0.5 inch margins to fit on a single page
    doc = SimpleDocTemplate(
        buffer, 
        pagesize=letter, 
        rightMargin=0.5 * inch, 
        leftMargin=0.5 * inch, 
        topMargin=0.5 * inch, 
        bottomMargin=0.5 * inch
    )
    
    fonts = resume_font_names()

    # Standardize on ATS-friendly sans typography that matches the app preview.
    title_style = ParagraphStyle(
        name="ResumeTitle",
        fontName=fonts["bold"],
        fontSize=18,
        leading=22,
        alignment=1, # Centered
        textColor=colors.HexColor("#111827")
    )
    
    contact_style = ParagraphStyle(
        name="ResumeContact",
        fontName=fonts["regular"],
        fontSize=9.5,
        leading=12.5,
        alignment=1, # Centered
        textColor=colors.HexColor("#374151")
    )
    
    header_style = ParagraphStyle(
        name="ResumeHeader",
        fontName=fonts["bold"],
        fontSize=10.5,
        leading=13,
        textColor=colors.HexColor("#111827")
    )
    
    body_style = ParagraphStyle(
        name="ResumeBody",
        fontName=fonts["regular"],
        fontSize=9.5,
        leading=13.2,
        alignment=0,
        textColor=colors.HexColor("#1f2937")
    )
    
    body_bold_style = ParagraphStyle(
        name="ResumeBodyBold",
        fontName=fonts["bold"],
        fontSize=9.5,
        leading=13.2,
        textColor=colors.HexColor("#1f2937")
    )
    
    body_italic_style = ParagraphStyle(
        name="ResumeBodyItalic",
        fontName=fonts["italic"],
        fontSize=9.5,
        leading=13.2,
        textColor=colors.HexColor("#1f2937")
    )
    
    bullet_style = ParagraphStyle(
        name="ResumeBullet",
        fontName=fonts["regular"],
        fontSize=9.5,
        leading=13.2,
        leftIndent=15,
        firstLineIndent=-9,
        textColor=colors.HexColor("#1f2937")
    )
    
    story = []
    lines = [line.strip() for line in resume_text.splitlines()]
    
    # Comprehensive set of standard section titles (case-insensitive)
    SECTION_NAMES = {
        "summary", "professional summary", "career objective", "objective",
        "experience", "work experience", "professional experience", "employment history",
        "education", "academic background", "academic credentials",
        "projects", "academic projects", "key projects", "project highlights", "personal projects",
        "technical skills", "skills", "core skills", "areas of expertise", "languages and technologies",
        "certifications", "courses & certifications", "achievements", "certifications & achievements"
    }
    
    # Parse header section (first few lines up to the first empty line or uppercase heading)
    header_lines = []
    idx = 0
    while idx < len(lines):
        line = lines[idx]
        if not line:
            idx += 1
            continue
        # Stop at first major section header
        if line.lower() in SECTION_NAMES:
            break
        header_lines.append(line)
        idx += 1
        
    # Render centered header
    if header_lines:
        name_line = header_lines[0]
        story.append(Paragraph(html.escape(name_line), title_style))
        story.append(Spacer(1, 0.04 * inch))
        
        for contact_line in header_lines[1:]:
            story.append(Paragraph(html.escape(contact_line), contact_style))
            story.append(Spacer(1, 0.02 * inch))
            
        story.append(Spacer(1, 0.1 * inch))
        
    content_width = 7.5 * inch # 8.5" width - 1.0" total margins
    
    while idx < len(lines):
        line = lines[idx]
        if not line:
            idx += 1
            continue
            
        # 1. Section Headers with full-width bottom divider line
        if line.lower() in SECTION_NAMES:
            header_table = Table([[Paragraph(html.escape(line.upper()), header_style)]], colWidths=[content_width])
            header_table.setStyle(TableStyle([
                ('LINEBELOW', (0,0), (-1,-1), 0.75, colors.HexColor("#111827")),
                ('BOTTOMPADDING', (0,0), (-1,-1), 1.5),
                ('TOPPADDING', (0,0), (-1,-1), 6),
                ('LEFTPADDING', (0,0), (-1,-1), 0),
                ('RIGHTPADDING', (0,0), (-1,-1), 0),
            ]))
            story.append(header_table)
            story.append(Spacer(1, 0.06 * inch))
            idx += 1
            continue
            
        # 2. Bullet points
        if line.startswith("•") or line.startswith("*") or line.startswith("-"):
            cleaned_bullet = re.sub(r"^[•\*\-\s]+", "", line)
            story.append(Paragraph(f"&bull; {html.escape(cleaned_bullet)}", bullet_style))
            story.append(Spacer(1, 0.02 * inch))
            idx += 1
            continue
            
        # 3. Left-Right Column Tables (detecting 3+ spaces gap)
        if "   " in line:
            parts = [p.strip() for p in re.split(r"\s{3,}", line) if p.strip()]
            if len(parts) == 2:
                left_text, right_text = parts[0], parts[1]
                
                # Apply bold to company names or school names
                left_style = body_bold_style if idx + 1 < len(lines) and ("Intern" in lines[idx+1] or "Developer" in lines[idx+1] or "Bachelor" in lines[idx+1] or "Secondary" in lines[idx+1] or "Degree" in lines[idx+1]) else body_style
                
                # If it's a role or degree, it's italic
                if any(role_word in left_text for role_word in ["Intern", "Developer", "Engineer", "Bachelor", "Secondary", "Secondary", "Degree", "Undergraduate"]):
                    left_style = body_italic_style
                    
                right_style = body_italic_style if "Present" in right_text or "-" in right_text or any(yr in right_text for yr in ["2022", "2026", "2020", "2021", "2018", "2019", "2023", "2024", "2025"]) else body_style
                
                tbl = Table([
                    [Paragraph(html.escape(left_text), left_style), 
                     Paragraph(html.escape(right_text), right_style)]
                ], colWidths=[content_width * 0.72, content_width * 0.28])
                
                tbl.setStyle(TableStyle([
                    ('ALIGN', (0,0), (0,-1), 'LEFT'),
                    ('ALIGN', (1,0), (1,-1), 'RIGHT'),
                    ('VALIGN', (0,0), (-1,-1), 'BOTTOM'),
                    ('BOTTOMPADDING', (0,0), (-1,-1), 1),
                    ('TOPPADDING', (0,0), (-1,-1), 1),
                    ('LEFTPADDING', (0,0), (-1,-1), 0),
                    ('RIGHTPADDING', (0,0), (-1,-1), 0),
                ]))
                story.append(tbl)
                story.append(Spacer(1, 0.02 * inch))
                idx += 1
                continue
                
        # 4. Standard text or Project Headers
        if "|" in line:
            parts = [p.strip() for p in line.split("|")]
            bold_title = parts[0]
            italic_tech = " | ".join(parts[1:])
            combined_text = f"<b>{html.escape(bold_title)}</b> <font color='#374151'>|</font> <i>{html.escape(italic_tech)}</i>"
            story.append(Paragraph(combined_text, body_style))
        elif ":" in line and any(line.startswith(prefix) for prefix in ["Languages:", "Developer Tools:", "Core CS Concepts:", "Soft Skills:"]):
            parts = line.split(":", 1)
            combined_text = f"<b>{html.escape(parts[0])}:</b>{html.escape(parts[1])}"
            story.append(Paragraph(combined_text, body_style))
        else:
            story.append(Paragraph(html.escape(line), body_style))
            
        story.append(Spacer(1, 0.02 * inch))
        idx += 1
        
    doc.build(story)
    return buffer.getvalue()


def sanitize_suggestions(suggestions: list[dict[str, str]], original_text: str = "") -> list[dict[str, str]]:
    import re
    sanitized = []
    
    # List of technical skills prefixes/categories
    TECH_PREFIXES = ["languages", "developer tools", "core cs concepts", "soft skills", "technical skills", "skills", "concepts"]
    
    for sug in suggestions:
        before = sug.get("before", "").strip()
        after = sug.get("after", "").strip()
        
        if not before or not after or before == after:
            continue
            
        before_lower = before.lower()
        after_lower = after.lower()
        
        # 1. Strip any ATS comments/metadata/debug text from 'after'
        after_clean = remove_ats_comments(after)
        after_clean = re.sub(r"^[\?•\*\-\✓\s\uf0b7\u2022\u25e6\ufffd\u25ca\u25a0]+", "", after_clean).strip()
        
        # If 'after' is empty after cleaning, skip
        if not after_clean:
            continue
            
        # 2. Prevent cross-section keyword leakage
        before_is_tech = any(before_lower.startswith(prefix) for prefix in TECH_PREFIXES) or ":" in before_lower[:20]
        after_is_tech = any(after_lower.startswith(prefix) for prefix in TECH_PREFIXES) or ":" in after_clean[:20]
        
        if after_is_tech and not before_is_tech:
            print(f"[REJECT LEAK] Rejecting suggestion because after is tech skills but before is not:\n  BEFORE: {before}\n  AFTER: {after}")
            continue
            
        # 3. If 'before' is an experience achievement bullet point, make sure 'after' is a sentence and not raw tools
        if len(before) > 30 and not before_is_tech:
            # If after starts with something like "VS Code," or "Languages:" or is just a comma-separated list
            # without standard sentence structure, reject it
            if after_is_tech or ":" in after_clean[:30] or ("," in after_clean and len(re.findall(r"\b\w+\b", after_clean)) < 8):
                print(f"[REJECT LIST] Rejecting experience optimization that is a raw skills list:\n  BEFORE: {before}\n  AFTER: {after}")
                continue
                
        # 4. Summary Section Preservation:
        if "undergraduate" in before_lower or "student" in before_lower or "degree" in before_lower:
            if "undergraduate" not in after_lower and "student" not in after_lower and "degree" not in after_lower:
                print(f"[REJECT SUMMARY] Rejecting summary change that deletes original context:\n  BEFORE: {before}\n  AFTER: {after}")
                continue
                
        # Update the suggestion with the cleaned after text
        sug["after"] = after_clean
        sanitized.append(sug)
        
    return sanitized


def remove_ats_comments(text: str) -> str:
    import re
    # Remove things like (ATS Keyword: React), [ATS Optimized], etc.
    cleaned = re.sub(r"\b(ATS\s*Keywords?:?\s*[^)]*)\b", "", text, flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(ATS\s*Optimized\s*[^)]*)\b", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\((?:ATS\s*)?Keyword[s]?:?\s*[^)]*\)", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\[(?:ATS\s*)?Keyword[s]?:?\s*[^\]]*\]", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\((?:Optimized\s*for\s*ATS|ATS\s*Optimized)\)", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\[(?:Optimized\s*for\s*ATS|ATS\s*Optimized)\]", "", cleaned, flags=re.IGNORECASE)
    # Clean up double spaces
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned


def clean_text_preserve_case(text: str) -> str:
    import re
    # Remove broken inline ATS comments/keywords
    cleaned = remove_ats_comments(text)
    # Standardize bullet symbols (including Private Use Area icons like \uf0b7, \u2022, \uFFFD, etc.)
    # and map them to clean standard '• ' bullets
    stripped_text = cleaned.strip()
    if re.match(r"^[\uF000-\uF8FF\uFFFD•\*\-\✓\u2022\u25e6\xad\u25ca\u25a0\?]", stripped_text):
        stripped_text = re.sub(r"^[\uF000-\uF8FF\uFFFD•\*\-\✓\u2022\u25e6\xad\u25ca\u25a0\?\s]+", "", stripped_text).strip()
        
    # Remove any Private Use Area (PUA) characters (\uF000 to \uF8FF, \uFFFD) from the rest of the text
    stripped_text = re.sub(r"[\uF000-\uF8FF\uFFFD\u25ca\u25a0]", "", stripped_text)
    stripped_text = stripped_text.replace("\xa0", " ")
    stripped_text = stripped_text.replace("\xad", "")
    stripped_text = re.sub(r"\s+", " ", stripped_text)
    return stripped_text.strip()


def clean_bullet_text(text: str) -> str:
    import re
    cleaned = re.sub(r"^[\?•\*\-\✓\s\uf0b7\u2022\u25e6\ufffd\u25ca\u25a0]+", "", text)
    cleaned = re.sub(r"[\uF000-\uF8FF\uFFFD\u25ca\u25a0]", "", cleaned)
    cleaned = cleaned.replace("\xa0", " ")
    cleaned = cleaned.replace("\xad", "")
    cleaned = cleaned.replace(" :", ":")
    cleaned = re.sub(r"\s+", " ", cleaned)
    return cleaned.strip().lower()


def is_bullet_span(span: dict) -> bool:
    import re
    text = span.get("text", "").strip()
    if not text:
        return False
    # Check if text is a known bullet symbol
    if text in ["•", "*", "-", "✓", "\uf0b7", "\u2022", "\u25e6", "?", "\ufffd", "", "\u25ca", "\u25a0"]:
        return True
    # Check if it consists only of bullet or PUA characters
    if re.match(r"^[\uF000-\uF8FF\uFFFD•\*\-\✓\u2022\u25e6\?\u25ca\u25a0]+$", text):
        return True
    return False


def get_bullet_style(span_text: str) -> str:
    import re
    text_stripped = span_text.strip()
    if not text_stripped:
        return ""
    # Match any of the common bullet symbols at the start
    match = re.match(r"^([•\*\-\✓\uf0b7\u2022\u25e6\ufffd\u25ca\u25a0])", text_stripped)
    if match:
        symbol = match.group(1)
        if symbol in ["\uf0b7", "\u2022", "\u25e6", "\ufffd", "", "\u25ca", "\u25a0"]:
            return "• " # Map unrenderable PUA codes to clean standard bullet
        return symbol + " "
    return ""


def adaptively_shorten_bullet(text: str, max_chars: int) -> str:
    import re
    if len(text) <= max_chars + 12:
        return text
        
    # List of common filler words and long phrases to shorten/remove
    replacements = [
        (r"\bsuccessfully\b", ""),
        (r"\bdramatically\b", ""),
        (r"\beffectively\b", ""),
        (r"\befficiently\b", ""),
        (r"\boperational efficiency\b", "efficiency"),
        (r"\bwith a focus on\b", "focusing on"),
        (r"\butilizing the\b", "using"),
        (r"\bintegration of\b", "integrating"),
        (r"\bdevelopment of\b", "developing"),
        (r"\bimplementation of\b", "implementing"),
        (r"\badditional\b", "extra"),
        (r"\breducing API response latency by 20%\b", "cutting latency by 20%"),
        (r"\bwith a 15% increase in efficiency\b", "boosting efficiency 15%"),
        (r"\bachieving 88% model evaluation precision\b", "achieving 88% precision"),
        (r"\bdesigned and developed\b", "developed"),
        (r"\barchitected and implemented\b", "implemented"),
        (r"\bcontributed to the\b", "assisted in"),
    ]
    
    shortened = text
    for pattern, repl in replacements:
        shortened = re.sub(pattern, repl, shortened, flags=re.IGNORECASE)
        # Clean up any double spaces caused by deletion
        shortened = re.sub(r"\s+", " ", shortened).strip()
        if len(shortened) <= max_chars:
            return shortened
            
    # If still too long, let's split into clauses and keep the most impactful ones
    if len(shortened) > max_chars:
        # Find the last space before max_chars
        truncated = shortened[:max_chars].rsplit(" ", 1)[0]
        # Make sure it ends with a period if it was cut off
        if not truncated.endswith("."):
            truncated = truncated.rstrip(",;- ") + "."
        return truncated
        
    return shortened


def edit_pdf_template(original_pdf_path: str, suggestions: list[dict[str, str]]) -> bytes:
    import fitz
    import re
    
    # 1. Run dynamic sanitization to maintain absolute section purity and prevent keyword leakages
    sanitized = sanitize_suggestions(suggestions, "")
    
    doc = fitz.open(original_pdf_path)
    
    # Standardize suggestions
    valid_suggestions = []
    for sug in sanitized:
        before = clean_bullet_text(sug.get("before", ""))
        # Clean but preserve case of 'after'!
        after = clean_text_preserve_case(sug.get("after", ""))
        if before and after and before != clean_bullet_text(after):
            valid_suggestions.append((before, after))
            
    # For each page in the PDF
    for page_num in range(len(doc)):
        page = doc[page_num]
        
        # Get dictionary representation of text
        text_dict = page.get_text("dict")
        blocks = text_dict.get("blocks", [])
        
        # Flatten all spans on the page in chronological reading order
        flat_spans = []
        for block in blocks:
            if "lines" not in block:
                continue
            for line in block["lines"]:
                for span in line["spans"]:
                    cleaned_span_text = clean_text_for_pdf(span["text"])
                    if cleaned_span_text:
                        span_copy = span.copy()
                        span_copy["cleaned_text"] = cleaned_span_text
                        flat_spans.append(span_copy)
                        
        # Now, check suggestions against the flat spans
        # We use a sliding window of spans to find matches for the 'before' text
        for before, after in valid_suggestions:
            clean_before = before
            if len(clean_before) < 15:
                continue
                
            match_found = False
            
            # Slide window size from 1 to 9 spans (ascending)
            # We want the MINIMAL spans that exactly match the string
            for window_size in range(1, 10):
                if match_found:
                    break
                for start_idx in range(len(flat_spans) - window_size + 1):
                    window_spans = flat_spans[start_idx : start_idx + window_size]
                    
                    # Concatenate span texts in the window
                    window_text = " ".join(s["cleaned_text"] for s in window_spans)
                    clean_window_text = clean_bullet_text(window_text)
                    
                    # Check matching — require the window text to match the before text exactly in length!
                    if len(clean_before) >= 15 and abs(len(clean_before) - len(clean_window_text)) <= 5 and (
                        clean_before in clean_window_text or clean_window_text in clean_before
                    ):
                        # Found matching spans sequence!
                        match_found = True
                        print(f"[MATCH FOUND] Suggestion before={repr(before)}")
                        print(f"              Matched text={repr(clean_window_text)}")
                        print(f"              start_idx={start_idx}, window_size={window_size}")
                        
                        matched_spans = list(window_spans)
                                
                        # Calculate exact bounding rectangle for these spans
                        x0 = min(s["bbox"][0] for s in matched_spans)
                        y0 = min(s["bbox"][1] for s in matched_spans)
                        x1 = max(s["bbox"][2] for s in matched_spans)
                        y1 = max(s["bbox"][3] for s in matched_spans)
                        
                        # Extract exact typography style metadata
                        orig_span = window_spans[0]
                        orig_font = orig_span.get("font", "Times-Roman")
                        orig_size = orig_span.get("size", 9.5)
                        
                        # Map standard font name
                        font_lower = orig_font.lower()
                        if "times" in font_lower or "serif" in font_lower or "roman" in font_lower or "georgia" in font_lower:
                            font_family = "times"
                        elif "courier" in font_lower or "mono" in font_lower:
                            font_family = "courier"
                        else:
                            font_family = "helvetica"
                            
                        is_bold = "bold" in font_lower or "bd" in font_lower
                        is_italic = "italic" in font_lower or "oblique" in font_lower or "it" in font_lower
                        
                        if font_family == "times":
                            if is_bold and is_italic:
                                pdf_font = "times-bolditalic"
                            elif is_bold:
                                pdf_font = "times-bold"
                            elif is_italic:
                                pdf_font = "times-italic"
                            else:
                                pdf_font = "times-roman"
                        elif font_family == "courier":
                            if is_bold and is_italic:
                                pdf_font = "courier-boldoblique"
                            elif is_bold:
                                pdf_font = "courier-bold"
                            elif is_italic:
                                pdf_font = "courier-oblique"
                            else:
                                pdf_font = "courier"
                        else:
                            if is_bold and is_italic:
                                pdf_font = "helvetica-boldoblique"
                            elif is_bold:
                                pdf_font = "helvetica-bold"
                            elif is_italic:
                                pdf_font = "helvetica-oblique"
                            else:
                                pdf_font = "helvetica"
                                
                        # Determine if we need to manually prepend a bullet
                        # If the FIRST matched span itself contains the bullet character, it WILL be redacted.
                        # So we must recreate it. But if the bullet was in a separate span, we didn't include it
                        # in matched_spans, so it won't be redacted and we don't need to prepend it!
                        bullet_prefix = ""
                        has_bullet = False
                        
                        first_span_text = matched_spans[0]["text"].strip()
                        import re
                        match = re.match(r"^([•\*\-\✓\uf0b7\u2022\u25e6\ufffd\u25ca\u25a0])", first_span_text)
                        if match:
                            # The bullet is inside the span we are redacting! We have to recreate it.
                            # We'll use a standard hyphen '-' because PyMuPDF standard fonts don't reliably render bullets ('?')
                            bullet_prefix = "- "
                            x0 = max(36, x0 - 4)
                            
                        # Calculate available capacity in characters
                        content_width = 558 - x0
                        chars_per_line = int(content_width / (orig_size * 0.45))
                        original_line_count = max(1, int(round((y1 - y0) / (orig_size * 1.35))))
                        max_chars = chars_per_line * original_line_count
                        
                        # Adaptively shorten the replacement text to prevent overflow and shrinking
                        # We don't want to shorten the added keywords, so we'll just use the raw 'after' string if it's tight.
                        shortened_after = adaptively_shorten_bullet(after, max_chars)
                        
                        final_text = bullet_prefix + shortened_after
                        
                        # Widen to right margin to cover full print width cleanly
                        redact_rect = fitz.Rect(max(36, x0 - 1.5), y0 - 1.5, min(576, max(x1 + 10, 558)), y1 + 1.5)
                        
                        # Redact ONLY these matching spans
                        page.add_redact_annot(redact_rect)
                        page.apply_redactions()
                        
                        # Create an insertion rect that is slightly taller at the bottom
                        # to give PyMuPDF's insert_textbox plenty of vertical breathing room,
                        # preventing it from shrinking the font size or failing to render!
                        insert_rect = fitz.Rect(redact_rect.x0, redact_rect.y0, redact_rect.x1, redact_rect.y1 + 4.0)
                        
                        # Insert text in exact same spot with identical typography, size, leading and indentation!
                        page.insert_textbox(
                            insert_rect,
                            final_text,
                            fontname=pdf_font,
                            fontsize=orig_size,
                            lineheight=1.15, # Tight leading to prevent overflow issues
                            align=0
                        )
                        break # Stop looking for this suggestion once matched
                        
    return doc.write()
