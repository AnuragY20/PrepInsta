from __future__ import annotations

import html
import json
import re
import shutil
import subprocess
import tempfile
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

ROLE_KEYWORDS: dict[str, list[str]] = {
    "frontend": ["React", "JavaScript", "TypeScript", "HTML", "CSS", "Redux", "Tailwind CSS", "REST APIs", "Accessibility", "Performance"],
    "software engineer intern": ["Python", "Java", "C++", "Data Structures", "Algorithms", "Git", "REST APIs", "SQL", "Testing", "Problem Solving"],
    "backend": ["Python", "FastAPI", "Node.js", "SQL", "MongoDB", "Redis", "Docker", "REST APIs", "Authentication", "Testing"],
    "full stack": ["React", "Node.js", "FastAPI", "MongoDB", "SQL", "REST APIs", "Docker", "Authentication", "Testing", "Deployment"],
    "data": ["SQL", "Python", "Pandas", "Statistics", "Excel", "Power BI", "Tableau", "Data Cleaning", "Dashboarding", "A/B Testing"],
    "ai": ["Python", "Machine Learning", "PyTorch", "TensorFlow", "LLMs", "Vector Databases", "MLOps", "Model Evaluation", "Pandas", "NumPy"],
}

ACTION_VERBS = {
    "achieved", "architected", "built", "created", "delivered", "designed", "developed", "implemented",
    "improved", "launched", "led", "optimized", "reduced", "shipped", "streamlined", "automated", "analyzed",
}

WEAK_VERBS = {"worked", "helped", "made", "did", "handled", "responsible", "participated", "used"}

SKILL_CATEGORIES = {
    "languages": {"python", "java", "javascript", "typescript", "c++", "c", "sql", "html", "css", "r"},
    "frameworks": {"react", "next.js", "node.js", "express", "fastapi", "django", "flask", "spring boot", "tailwind css", "redux", "rest apis"},
    "libraries": {"pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "matplotlib", "recharts"},
    "databases": {"mongodb", "postgresql", "mysql", "redis", "firebase", "sqlite"},
    "cloud": {"aws", "azure", "gcp", "docker", "kubernetes", "vercel", "netlify"},
    "tools": {"git", "github", "postman", "figma", "jira", "linux", "ci/cd", "github actions", "vs code"},
}


@dataclass
class ParsedLine:
    text: str
    index: int


def blank_resume() -> dict[str, Any]:
    return {
        "personalInfo": {},
        "summary": "",
        "education": [],
        "experience": [],
        "projects": [],
        "skills": [],
        "certifications": [],
    }


def normalize_lines(text: str) -> list[ParsedLine]:
    lines = []
    for index, raw in enumerate(text.replace("\r", "\n").split("\n")):
        line = re.sub(r"\s+", " ", raw).strip()
        if line:
            lines.append(ParsedLine(line, index))
    return lines


def detect_section(line: str) -> str | None:
    value = re.sub(r"[^a-z ]", "", line.lower()).strip()
    aliases = {
        "summary": "summary",
        "professional summary": "summary",
        "objective": "summary",
        "education": "education",
        "academic background": "education",
        "experience": "experience",
        "work experience": "experience",
        "professional experience": "experience",
        "employment": "experience",
        "projects": "projects",
        "project experience": "projects",
        "technical skills": "skills",
        "skills": "skills",
        "technologies": "skills",
        "certifications": "certifications",
        "certificates": "certifications",
        "achievements": "certifications",
    }
    return aliases.get(value)


def parse_personal_info(lines: list[ParsedLine]) -> dict[str, str]:
    header_lines = []
    for item in lines[:8]:
        if detect_section(item.text):
            break
        header_lines.append(item.text)
    header = " ".join(header_lines)
    email_match = re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", header)
    phone_match = re.search(r"(?:\+?\d[\d ()-]{7,}\d)", header)
    links = re.findall(r"(?:https?://)?(?:www\.)?(?:linkedin\.com|github\.com|[\w-]+\.dev|[\w-]+\.io)[^\s,|]*", header, flags=re.I)
    first_non_contact = lines[0].text if lines else ""
    if email_match and first_non_contact == email_match.group(0) and len(lines) > 1:
        first_non_contact = lines[1].text
    return {
        "name": first_non_contact[:80],
        "email": email_match.group(0) if email_match else "",
        "phone": clean_phone(phone_match.group(0)) if phone_match else "",
        "location": infer_location(header),
        "links": list(dict.fromkeys(links))[:4],
    }


def clean_phone(value: str) -> str:
    cleaned = value.strip()
    digits = re.sub(r"\D", "", cleaned)
    if len(digits) < 10 or re.search(r"\b(19|20)\d{2}\s*[-–]\s*(19|20)\d{2}\b", cleaned):
        return ""
    return cleaned


def infer_location(header: str) -> str:
    parts = [part.strip() for part in re.split(r"[|•,]", header) if part.strip()]
    for part in parts:
        if len(part) > 60:
            continue
        if re.search(r"\b(remote|india|usa|delhi|noida|bengaluru|bangalore|mumbai|hyderabad|pune|chennai)\b", part, re.I):
            return part[:80]
    return ""


def split_sections(lines: list[ParsedLine]) -> dict[str, list[str]]:
    sections = {key: [] for key in ["summary", "education", "experience", "projects", "skills", "certifications"]}
    current = None
    for item in lines:
        section = detect_section(item.text)
        if section:
            current = section
            continue
        if current:
            sections[current].append(item.text)
    return sections


def parse_resume_to_schema(text: str) -> dict[str, Any]:
    lines = normalize_lines(text)
    sections = split_sections(lines)
    resume = blank_resume()
    resume["personalInfo"] = parse_personal_info(lines)
    resume["summary"] = " ".join(sections["summary"])[:700]
    resume["education"] = parse_grouped_section(sections["education"], ["school", "degree", "location", "dates"])
    resume["experience"] = parse_role_section(sections["experience"])
    resume["projects"] = parse_project_section(sections["projects"])
    resume["skills"] = categorize_skills(sections["skills"] or [line.text for line in lines])
    resume["certifications"] = parse_simple_list(sections["certifications"])
    return resume


def parse_grouped_section(lines: list[str], fields: list[str]) -> list[dict[str, Any]]:
    groups = group_by_bullets(lines)
    result = []
    for group in groups:
        text = " ".join(group["headers"])
        item = {field: "" for field in fields}
        item["details"] = group["bullets"]
        if fields[0] == "school":
            item["school"] = group["headers"][0] if group["headers"] else text[:80]
            item["degree"] = group["headers"][1] if len(group["headers"]) > 1 else ""
        else:
            item["title"] = group["headers"][0] if group["headers"] else text[:80]
        item["dates"] = extract_dates(text)
        item["location"] = infer_location(text)
        result.append(item)
    return result[:5]


def group_by_bullets(lines: list[str]) -> list[dict[str, list[str]]]:
    groups: list[dict[str, list[str]]] = []
    current = {"headers": [], "bullets": []}
    for line in lines:
        if is_bullet(line):
            current["bullets"].append(clean_bullet(line))
            continue
        if current["headers"] and current["bullets"]:
            groups.append(current)
            current = {"headers": [], "bullets": []}
        current["headers"].append(line)
    if current["headers"] or current["bullets"]:
        groups.append(current)
    return groups


def parse_role_section(lines: list[str]) -> list[dict[str, Any]]:
    groups = group_by_bullets(lines)
    roles = []
    for group in groups:
        headers = group["headers"]
        combined = " ".join(headers)
        roles.append({
            "company": headers[0] if headers else "",
            "title": headers[1] if len(headers) > 1 else "",
            "location": infer_location(combined),
            "dates": extract_dates(combined),
            "bullets": group["bullets"],
        })
    return roles[:6]


def parse_project_section(lines: list[str]) -> list[dict[str, Any]]:
    groups = group_by_bullets(lines)
    projects = []
    for group in groups:
        header = group["headers"][0] if group["headers"] else ""
        title, technologies = split_project_header(header)
        projects.append({"name": title, "technologies": technologies, "bullets": group["bullets"]})
    return projects[:6]


def split_project_header(header: str) -> tuple[str, list[str]]:
    if "|" in header:
        name, tech = header.split("|", 1)
        return name.strip(), [part.strip() for part in re.split(r"[,/]", tech) if part.strip()]
    return header.strip(), []


def parse_simple_list(lines: list[str]) -> list[str]:
    items = []
    for line in lines:
        cleaned = clean_bullet(line)
        items.extend(part.strip() for part in re.split(r"[,;|]", cleaned) if part.strip())
    return list(dict.fromkeys(items))[:12]


def categorize_skills(lines: list[str]) -> list[dict[str, Any]]:
    lowered = "\n".join(lines).lower()
    categories = []
    for category, terms in SKILL_CATEGORIES.items():
        present = sorted({term for term in terms if re.search(rf"(?<![a-z0-9+#.-]){re.escape(term)}(?![a-z0-9+#.-])", lowered)})
        if present:
            categories.append({"category": category.title(), "items": [format_skill(item) for item in present]})
    if not categories and lines:
        categories.append({"category": "Tools", "items": parse_simple_list(lines)[:14]})
    return categories


def format_skill(value: str) -> str:
    special = {
        "aws": "AWS",
        "gcp": "GCP",
        "sql": "SQL",
        "html": "HTML",
        "css": "CSS",
        "ci/cd": "CI/CD",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "tailwind css": "Tailwind CSS",
        "rest apis": "REST APIs",
        "node.js": "Node.js",
        "next.js": "Next.js",
        "numpy": "NumPy",
        "pandas": "pandas",
    }
    return special.get(value, value.title().replace(".Js", ".js"))


def is_bullet(line: str) -> bool:
    return bool(re.match(r"^[•*\-\u2022]\s*", line.strip()))


def clean_bullet(line: str) -> str:
    return re.sub(r"^[•*\-\u2022]\s*", "", line.strip()).strip()


def extract_dates(text: str) -> str:
    match = re.search(r"((?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4})\s*(?:-|–|to)\s*((?:Present|Current)|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?\s+\d{4}|\d{4})", text, re.I)
    return f"{match.group(1)} - {match.group(2)}" if match else ""


def extract_job_profile(role: str, job_description: str, target_company: str = "", experience_level: str = "") -> dict[str, Any]:
    source = f"{role}\n{target_company}\n{experience_level}\n{job_description}".lower()
    role_key = next((key for key in ROLE_KEYWORDS if key in role.lower()), "full stack")
    keywords = {format_skill(keyword.lower()) for keyword in ROLE_KEYWORDS.get(role_key, ROLE_KEYWORDS["full stack"])}
    for category_terms in SKILL_CATEGORIES.values():
        for term in category_terms:
            if len(term) > 1 and re.search(rf"(?<![a-z0-9+#.-]){re.escape(term)}(?![a-z0-9+#.-])", source):
                keywords.add(format_skill(term))
    responsibilities = []
    for sentence in re.split(r"[.\n;]", job_description):
        if any(marker in sentence.lower() for marker in ["develop", "build", "design", "collaborate", "maintain", "optimize", "test"]):
            responsibilities.append(sentence.strip())
    return {
        "roleName": role,
        "experienceLevel": experience_level,
        "targetCompany": target_company,
        "keywords": sorted({keyword.lower(): keyword for keyword in keywords}.values()),
        "skills": sorted({keyword.lower(): keyword for keyword in keywords}.values()),
        "tools": [kw for kw in sorted(keywords) if kw.lower() in SKILL_CATEGORIES["tools"] | SKILL_CATEGORIES["cloud"]],
        "frameworks": [kw for kw in sorted(keywords) if kw.lower() in SKILL_CATEGORIES["frameworks"]],
        "responsibilities": responsibilities[:8],
    }


def match_resume_to_job(parsed_resume: dict[str, Any], job_profile: dict[str, Any]) -> dict[str, Any]:
    resume_text = json.dumps(parsed_resume).lower()
    keywords = job_profile.get("keywords", [])
    matched = [keyword for keyword in keywords if keyword.lower() in resume_text]
    missing = [keyword for keyword in keywords if keyword.lower() not in resume_text]
    return {"matchedKeywords": matched, "missingKeywords": missing}


def score_resume(parsed_resume: dict[str, Any], optimized_resume: dict[str, Any], job_profile: dict[str, Any], match: dict[str, Any]) -> dict[str, Any]:
    keywords = job_profile.get("keywords", [])
    keyword_coverage = round(len(match["matchedKeywords"]) / max(1, len(keywords)) * 100)
    experience_quality = section_quality(optimized_resume.get("experience", []), is_project=False)
    project_quality = section_quality(optimized_resume.get("projects", []), is_project=True)
    skills_match = skills_match_score(optimized_resume, keywords)
    formatting = formatting_score(optimized_resume)
    weighted = round(
        keyword_coverage * 0.30
        + experience_quality * 0.25
        + project_quality * 0.20
        + skills_match * 0.15
        + formatting * 0.10
    )
    recommendations = build_recommendations(parsed_resume, optimized_resume, match, experience_quality, project_quality)
    return {
        "atsScore": weighted,
        "scoreLabel": score_label(weighted),
        "keywordCoverage": keyword_coverage,
        "missingKeywords": match["missingKeywords"],
        "matchedKeywords": match["matchedKeywords"],
        "breakdown": {
            "keywordCoverage": keyword_coverage,
            "experienceQuality": experience_quality,
            "projectQuality": project_quality,
            "skillsMatch": skills_match,
            "formatting": formatting,
        },
        "weights": {
            "keywordCoverage": 30,
            "experienceQuality": 25,
            "projectQuality": 20,
            "skillsMatch": 15,
            "formatting": 10,
        },
        "recommendations": recommendations,
    }


def section_quality(items: list[dict[str, Any]], is_project: bool) -> int:
    bullets = [bullet for item in items for bullet in item.get("bullets", [])]
    if not bullets:
        return 20
    action = sum(starts_with_action(bullet) for bullet in bullets) / len(bullets) * 35
    metrics = sum(has_metric(bullet) for bullet in bullets) / len(bullets) * 35
    length = sum(12 <= len(bullet.split()) <= 32 for bullet in bullets) / len(bullets) * 20
    tech = sum(has_tech_signal(bullet) for bullet in bullets) / len(bullets) * (10 if not is_project else 18)
    return min(100, round(action + metrics + length + tech))


def starts_with_action(text: str) -> bool:
    first = re.sub(r"[^a-z]", "", text.lower().split(" ")[0]) if text.split() else ""
    return first in ACTION_VERBS


def has_metric(text: str) -> bool:
    return bool(re.search(r"\b\d+[%+x]?\b|\b(users|latency|load time|revenue|accuracy|throughput|requests|sessions)\b", text, re.I))


def has_tech_signal(text: str) -> bool:
    lowered = text.lower()
    return any(term in lowered for terms in SKILL_CATEGORIES.values() for term in terms)


def skills_match_score(resume: dict[str, Any], keywords: list[str]) -> int:
    skills_text = json.dumps(resume.get("skills", [])).lower()
    if not keywords:
        return 80
    return round(sum(1 for keyword in keywords if keyword.lower() in skills_text) / len(keywords) * 100)


def formatting_score(resume: dict[str, Any]) -> int:
    required = ["education", "experience", "projects", "skills"]
    present = sum(bool(resume.get(section)) for section in required)
    has_contact = bool(resume.get("personalInfo", {}).get("email"))
    total_bullets = sum(len(item.get("bullets", [])) for section in ["experience", "projects"] for item in resume.get(section, []))
    return min(100, round(present / len(required) * 75 + (15 if has_contact else 0) + (10 if total_bullets >= 4 else 0)))


def score_label(score: int) -> str:
    if score < 50:
        return "Poor"
    if score < 70:
        return "Average"
    if score < 85:
        return "Strong"
    if score < 95:
        return "Excellent"
    return "Exceptional"


def build_recommendations(original: dict[str, Any], optimized: dict[str, Any], match: dict[str, Any], experience_quality: int, project_quality: int) -> list[dict[str, str]]:
    recommendations = []
    for keyword in match["missingKeywords"][:8]:
        recommendations.append({"type": "Missing keyword", "message": f"Add truthful evidence for {keyword} if you have used it."})
    if experience_quality < 80:
        recommendations.append({"type": "Experience", "message": "Add measurable results to experience bullets where real metrics are available."})
    if project_quality < 80:
        recommendations.append({"type": "Projects", "message": "Project lacks measurable impact. Add deployment, usage, performance, or evaluation metrics."})
    if not original.get("summary"):
        recommendations.append({"type": "Summary", "message": "Add a concise role-specific summary under 4 lines."})
    return recommendations[:12]


def optimize_resume_schema(parsed_resume: dict[str, Any], job_profile: dict[str, Any]) -> tuple[dict[str, Any], list[dict[str, str]]]:
    optimized = deepcopy(parsed_resume)
    diff: list[dict[str, str]] = []
    optimized["summary"] = build_summary(parsed_resume, job_profile)
    for section in ["experience", "projects"]:
        for item in optimized.get(section, []):
            new_bullets = []
            for bullet in item.get("bullets", []):
                rewritten = rewrite_bullet(bullet, item, job_profile, section)
                new_bullets.append(rewritten)
                if rewritten != bullet:
                    diff.append({"section": section.title(), "original": bullet, "improved": rewritten})
            item["bullets"] = new_bullets
    optimized["skills"] = merge_skills(parsed_resume.get("skills", []), job_profile)
    return optimized, diff


def build_summary(resume: dict[str, Any], job_profile: dict[str, Any]) -> str:
    role = job_profile.get("roleName") or "Software Engineer"
    company = job_profile.get("targetCompany")
    skills = job_profile.get("matchedKeywords") or job_profile.get("keywords", [])[:4]
    skills_text = ", ".join(skills[:4])
    suffix = f" for {company}" if company else ""
    return f"{role} candidate{suffix} with hands-on experience across {skills_text}. Focused on building reliable, ATS-aligned products with clear ownership, measurable delivery, and strong collaboration."


def rewrite_bullet(bullet: str, item: dict[str, Any], job_profile: dict[str, Any], section: str) -> str:
    words = bullet.split()
    if not words:
        return bullet
    first = re.sub(r"[^a-z]", "", words[0].lower())
    rewritten = bullet
    if first in WEAK_VERBS or not starts_with_action(bullet):
        content = re.sub(r"^(worked\s+on|helped\s+with|made|did|handled|responsible\s+for|used)\s+", "", bullet, flags=re.I).strip()
        rewritten = f"Developed {content}".strip()
    if not has_tech_signal(rewritten):
        technology = first_truthful_keyword(item, job_profile)
        if technology:
            rewritten = rewritten.rstrip(".") + f" using {technology}."
    if section == "projects" and item.get("technologies"):
        tech = ", ".join(item["technologies"][:3])
        if tech and tech.lower() not in rewritten.lower():
            rewritten = rewritten.rstrip(".") + f" with {tech}."
    if has_metric(bullet):
        return ensure_period(rewritten)
    return ensure_period(rewritten)


def first_truthful_keyword(item: dict[str, Any], job_profile: dict[str, Any]) -> str:
    item_text = json.dumps(item).lower()
    for keyword in job_profile.get("keywords", []):
        if keyword.lower() in item_text:
            return keyword
    return ""


def ensure_period(text: str) -> str:
    text = re.sub(r"\s+", " ", text).strip()
    return text if text.endswith((".", "!", "?")) else f"{text}."


def merge_skills(skills: list[dict[str, Any]], job_profile: dict[str, Any]) -> list[dict[str, Any]]:
    existing_text = json.dumps(skills).lower()
    merged = deepcopy(skills)
    for keyword in job_profile.get("keywords", []):
        if keyword.lower() not in existing_text:
            continue
        category = category_for_skill(keyword)
        target = next((item for item in merged if item.get("category", "").lower() == category.lower()), None)
        if not target:
            target = {"category": category, "items": []}
            merged.append(target)
        if keyword not in target["items"]:
            target["items"].append(keyword)
    return merged


def category_for_skill(skill: str) -> str:
    lowered = skill.lower()
    for category, terms in SKILL_CATEGORIES.items():
        if lowered in terms:
            return category.title()
    return "Tools"


def build_heatmap(report: dict[str, Any]) -> list[dict[str, Any]]:
    breakdown = report.get("breakdown", {})
    return [
        {"section": "Keywords", "status": status_for_score(breakdown.get("keywordCoverage", 0)), "score": breakdown.get("keywordCoverage", 0)},
        {"section": "Experience", "status": status_for_score(breakdown.get("experienceQuality", 0)), "score": breakdown.get("experienceQuality", 0)},
        {"section": "Projects", "status": status_for_score(breakdown.get("projectQuality", 0)), "score": breakdown.get("projectQuality", 0)},
        {"section": "Skills", "status": status_for_score(breakdown.get("skillsMatch", 0)), "score": breakdown.get("skillsMatch", 0)},
        {"section": "Formatting", "status": status_for_score(breakdown.get("formatting", 0)), "score": breakdown.get("formatting", 0)},
    ]


def status_for_score(score: int) -> str:
    if score >= 85:
        return "Strong"
    if score >= 65:
        return "Needs polish"
    return "Weak"


JAKE_TEMPLATE = r"""\documentclass[letterpaper,11pt]{article}
\usepackage{latexsym}
\usepackage[empty]{fullpage}
\usepackage{titlesec}
\usepackage{marvosym}
\usepackage[usenames,dvipsnames]{color}
\usepackage{enumitem}
\usepackage[hidelinks]{hyperref}
\usepackage{fancyhdr}
\usepackage[english]{babel}
\usepackage{tabularx}
\usepackage[T1]{fontenc}
\usepackage{lmodern}

\pagestyle{fancy}
\fancyhf{}
\fancyfoot{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}
\addtolength{\oddsidemargin}{-0.5in}
\addtolength{\evensidemargin}{-0.5in}
\addtolength{\textwidth}{1in}
\addtolength{\topmargin}{-.5in}
\addtolength{\textheight}{1.0in}
\urlstyle{same}
\raggedbottom
\raggedright
\setlength{\tabcolsep}{0in}
\titleformat{\section}{\vspace{-4pt}\scshape\raggedright\large}{}{0em}{}[\color{black}\titlerule \vspace{-5pt}]
\pdfgentounicode=1

\newcommand{\resumeItem}[1]{\item\small{{#1 \vspace{-2pt}}}}
\newcommand{\resumeSubheading}[4]{\vspace{-2pt}\item
  \begin{tabular*}{0.97\textwidth}[t]{l@{\extracolsep{\fill}}r}
    \textbf{#1} & #2 \\
    \textit{\small#3} & \textit{\small #4} \\
  \end{tabular*}\vspace{-7pt}}
\newcommand{\resumeProjectHeading}[2]{\item
  \begin{tabular*}{0.97\textwidth}{l@{\extracolsep{\fill}}r}
    \small#1 & #2 \\
  \end{tabular*}\vspace{-7pt}}
\newcommand{\resumeSubItem}[1]{\resumeItem{#1}\vspace{-4pt}}
\renewcommand\labelitemii{$\vcenter{\hbox{\tiny$\bullet$}}$}
\newcommand{\resumeSubHeadingListStart}{\begin{itemize}[leftmargin=0.15in, label={}]}
\newcommand{\resumeSubHeadingListEnd}{\end{itemize}}
\newcommand{\resumeItemListStart}{\begin{itemize}}
\newcommand{\resumeItemListEnd}{\end{itemize}\vspace{-5pt}}

\begin{document}
\begin{center}
  \textbf{\Huge \scshape {{NAME}}} \\ \vspace{1pt}
  \small {{PHONE}} $|$ \href{mailto:{{EMAIL}}}{\underline{{EMAIL}}} {{LINKS}}
\end{center}

{{SUMMARY}}
{{EDUCATION}}
{{EXPERIENCE}}
{{PROJECTS}}
{{SKILLS}}
\end{document}
"""


def latex_escape(value: Any) -> str:
    text = str(value or "")
    replacements = {
        "\\": r"\textbackslash{}",
        "&": r"\&",
        "%": r"\%",
        "$": r"\$",
        "#": r"\#",
        "_": r"\_",
        "{": r"\{",
        "}": r"\}",
        "~": r"\textasciitilde{}",
        "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(char, char) for char in text)


def render_jake_latex(resume: dict[str, Any]) -> str:
    personal = resume.get("personalInfo", {})
    links = "".join(f" $|$ \\href{{{latex_escape(link)}}}{{\\underline{{{latex_escape(link)}}}}}" for link in personal.get("links", []))
    values = {
        "{{NAME}}": latex_escape(personal.get("name", "Candidate Name")),
        "{{PHONE}}": latex_escape(personal.get("phone", "")),
        "{{EMAIL}}": latex_escape(personal.get("email", "")),
        "{{LINKS}}": links,
        "{{SUMMARY}}": render_summary(resume.get("summary")),
        "{{EDUCATION}}": render_education(resume.get("education", [])),
        "{{EXPERIENCE}}": render_experience(resume.get("experience", [])),
        "{{PROJECTS}}": render_projects(resume.get("projects", [])),
        "{{SKILLS}}": render_skills(resume.get("skills", [])),
    }
    latex = JAKE_TEMPLATE
    for placeholder, replacement in values.items():
        latex = latex.replace(placeholder, replacement)
    return latex


def render_summary(summary: str) -> str:
    return ""


def render_education(items: list[dict[str, Any]]) -> str:
    if not items:
        return ""
    rows = ["\\section{Education}", "\\resumeSubHeadingListStart"]
    for item in items:
        rows.extend(
            [
                "  \\resumeSubheading",
                f"    {{{latex_escape(item.get('school'))}}}{{{latex_escape(item.get('location'))}}}",
                f"    {{{latex_escape(item.get('degree'))}}}{{{latex_escape(item.get('dates'))}}}",
            ]
        )
    rows.append("\\resumeSubHeadingListEnd")
    return "\n".join(rows)


def render_experience(items: list[dict[str, Any]]) -> str:
    if not items:
        return ""
    rows = ["\\section{Experience}", "\\resumeSubHeadingListStart"]
    for item in items:
        rows.extend(
            [
                "  \\resumeSubheading",
                f"    {{{latex_escape(item.get('title') or item.get('company'))}}}{{{latex_escape(item.get('dates'))}}}",
                f"    {{{latex_escape(item.get('company'))}}}{{{latex_escape(item.get('location'))}}}",
                "    \\resumeItemListStart",
            ]
        )
        for bullet in item.get("bullets", [])[:5]:
            rows.append(f"      \\resumeItem{{{latex_escape(bullet)}}}")
        rows.append("    \\resumeItemListEnd")
    rows.append("\\resumeSubHeadingListEnd")
    return "\n".join(rows)


def render_projects(items: list[dict[str, Any]]) -> str:
    if not items:
        return ""
    rows = ["\\section{Projects}", "\\resumeSubHeadingListStart"]
    for item in items:
        tech = ", ".join(item.get("technologies", []))
        heading = f"\\textbf{{{latex_escape(item.get('name'))}}}"
        if tech:
            heading += f" $|$ \\emph{{{latex_escape(tech)}}}"
        rows.extend(
            [
                "  \\resumeProjectHeading",
                f"    {{{heading}}}{{{latex_escape(item.get('dates', ''))}}}",
                "    \\resumeItemListStart",
            ]
        )
        for bullet in item.get("bullets", [])[:5]:
            rows.append(f"      \\resumeItem{{{latex_escape(bullet)}}}")
        rows.append("    \\resumeItemListEnd")
    rows.append("\\resumeSubHeadingListEnd")
    return "\n".join(rows)


def render_skills(items: list[dict[str, Any]]) -> str:
    if not items:
        return ""
    grouped = normalize_jake_skill_groups(items)
    rows = ["\\section{Technical Skills}", "\\begin{itemize}[leftmargin=0.15in, label={}]", "\\small{\\item{"]
    ordered_labels = ["Languages", "Frameworks", "Developer Tools", "Libraries"]
    for index, label in enumerate(ordered_labels):
        suffix = " \\\\" if index < len(ordered_labels) - 1 else ""
        rows.append(f"  \\textbf{{{label}}}{{: {latex_escape(', '.join(grouped[label]))}}}{suffix}")
    rows.append("}}")
    rows.append("\\end{itemize}")
    return "\n".join(rows)


def normalize_jake_skill_groups(items: list[dict[str, Any]]) -> dict[str, list[str]]:
    grouped = {"Languages": [], "Frameworks": [], "Developer Tools": [], "Libraries": []}
    category_map = {
        "languages": "Languages",
        "frameworks": "Frameworks",
        "databases": "Developer Tools",
        "cloud": "Developer Tools",
        "tools": "Developer Tools",
        "developer tools": "Developer Tools",
        "libraries": "Libraries",
    }
    for item in items:
        target = category_map.get(str(item.get("category", "")).lower(), "Developer Tools")
        for skill in item.get("items", []):
            if skill and skill not in grouped[target]:
                grouped[target].append(skill)
    return grouped


def compile_latex_to_pdf(latex_source: str) -> bytes | None:
    if not shutil.which("pdflatex"):
        return None
    with tempfile.TemporaryDirectory() as tmp:
        tex_path = Path(tmp) / "resume.tex"
        pdf_path = Path(tmp) / "resume.pdf"
        tex_path.write_text(latex_source, encoding="utf-8")
        try:
            subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", "-halt-on-error", "resume.tex"],
                cwd=tmp,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                timeout=25,
            )
            return pdf_path.read_bytes()
        except Exception:
            return None


def fallback_pdf_from_resume(resume: dict[str, Any]) -> bytes:
    buffer = tempfile.SpooledTemporaryFile()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=0.5 * inch,
        leftMargin=0.5 * inch,
        topMargin=0.36 * inch,
        bottomMargin=0.45 * inch,
    )
    width = letter[0] - doc.leftMargin - doc.rightMargin
    title = ParagraphStyle("JakeTitle", fontName="Times-Bold", fontSize=20, leading=23, alignment=1, textColor=colors.black)
    contact_style = ParagraphStyle("JakeContact", fontName="Times-Roman", fontSize=8.2, leading=9.5, alignment=1, textColor=colors.black)
    section_style = ParagraphStyle("JakeSection", fontName="Times-Roman", fontSize=10.2, leading=12, textColor=colors.black)
    left_bold = ParagraphStyle("JakeLeftBold", fontName="Times-Bold", fontSize=10, leading=11.5, textColor=colors.black)
    right_body = ParagraphStyle("JakeRight", fontName="Times-Roman", fontSize=9.2, leading=10.5, alignment=2, textColor=colors.black)
    italic_left = ParagraphStyle("JakeItalicLeft", fontName="Times-Italic", fontSize=9, leading=10.2, textColor=colors.black)
    italic_right = ParagraphStyle("JakeItalicRight", fontName="Times-Italic", fontSize=9, leading=10.2, alignment=2, textColor=colors.black)
    bullet_style = ParagraphStyle("JakeBullet", fontName="Times-Roman", fontSize=8.7, leading=10.3, leftIndent=26, firstLineIndent=-9, textColor=colors.black)
    skill_style = ParagraphStyle("JakeSkills", fontName="Times-Roman", fontSize=8.7, leading=10.2, leftIndent=12, textColor=colors.black)
    story: list[Any] = []
    personal = resume.get("personalInfo", {})
    story.append(Paragraph(html.escape(personal.get("name", "Candidate Name")), title))
    contact_parts = [personal.get("phone"), personal.get("email"), *personal.get("links", [])]
    contact = " | ".join(part for part in contact_parts if part)
    if contact:
        story.append(Paragraph(html.escape(contact), contact_style))
    story.append(Spacer(1, 0.12 * inch))

    add_jake_education(story, resume.get("education", []), width, section_style, left_bold, right_body, italic_left, italic_right)
    add_jake_experience(story, resume.get("experience", []), width, section_style, left_bold, right_body, italic_left, italic_right, bullet_style)
    add_jake_projects(story, resume.get("projects", []), width, section_style, left_bold, right_body, bullet_style)
    add_jake_skills(story, resume.get("skills", []), width, section_style, skill_style)

    doc.build(story)
    buffer.seek(0)
    return buffer.read()


def add_section_heading(story: list[Any], title: str, width: float, section_style: ParagraphStyle) -> None:
    table = Table([[Paragraph(title.upper(), section_style)]], colWidths=[width])
    table.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 0.6, colors.black),
        ("LEFTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 3),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 1),
    ]))
    story.append(table)


def add_two_row_heading(
    story: list[Any],
    left_top: str,
    right_top: str,
    left_bottom: str,
    right_bottom: str,
    width: float,
    left_bold: ParagraphStyle,
    right_body: ParagraphStyle,
    italic_left: ParagraphStyle,
    italic_right: ParagraphStyle,
) -> None:
    table = Table(
        [
            [Paragraph(html.escape(left_top), left_bold), Paragraph(html.escape(right_top), right_body)],
            [Paragraph(html.escape(left_bottom), italic_left), Paragraph(html.escape(right_bottom), italic_right)],
        ],
        colWidths=[width * 0.68, width * 0.32],
    )
    table.setStyle(TableStyle([
        ("LEFTPADDING", (0, 0), (-1, -1), 12),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(table)


def add_bullets(story: list[Any], bullets: list[str], bullet_style: ParagraphStyle) -> None:
    for bullet in bullets[:6]:
        story.append(Paragraph(html.escape(bullet), bullet_style, bulletText="•"))


def add_jake_education(
    story: list[Any],
    items: list[dict[str, Any]],
    width: float,
    section_style: ParagraphStyle,
    left_bold: ParagraphStyle,
    right_body: ParagraphStyle,
    italic_left: ParagraphStyle,
    italic_right: ParagraphStyle,
) -> None:
    if not items:
        return
    add_section_heading(story, "Education", width, section_style)
    for item in items:
        add_two_row_heading(
            story,
            item.get("school", ""),
            item.get("location", ""),
            item.get("degree", ""),
            item.get("dates", ""),
            width,
            left_bold,
            right_body,
            italic_left,
            italic_right,
        )
    story.append(Spacer(1, 0.05 * inch))


def add_jake_experience(
    story: list[Any],
    items: list[dict[str, Any]],
    width: float,
    section_style: ParagraphStyle,
    left_bold: ParagraphStyle,
    right_body: ParagraphStyle,
    italic_left: ParagraphStyle,
    italic_right: ParagraphStyle,
    bullet_style: ParagraphStyle,
) -> None:
    if not items:
        return
    add_section_heading(story, "Experience", width, section_style)
    for item in items:
        add_two_row_heading(
            story,
            item.get("title") or item.get("company", ""),
            item.get("dates", ""),
            item.get("company", ""),
            item.get("location", ""),
            width,
            left_bold,
            right_body,
            italic_left,
            italic_right,
        )
        add_bullets(story, item.get("bullets", []), bullet_style)
        story.append(Spacer(1, 0.03 * inch))


def add_jake_projects(
    story: list[Any],
    items: list[dict[str, Any]],
    width: float,
    section_style: ParagraphStyle,
    left_bold: ParagraphStyle,
    right_body: ParagraphStyle,
    bullet_style: ParagraphStyle,
) -> None:
    if not items:
        return
    add_section_heading(story, "Projects", width, section_style)
    for item in items:
        tech = ", ".join(item.get("technologies", []))
        heading = f"<b>{html.escape(item.get('name', ''))}</b>"
        if tech:
            heading += f" | <i>{html.escape(tech)}</i>"
        table = Table(
            [[Paragraph(heading, left_bold), Paragraph(html.escape(item.get("dates", "")), right_body)]],
            colWidths=[width * 0.72, width * 0.28],
        )
        table.setStyle(TableStyle([
            ("LEFTPADDING", (0, 0), (-1, -1), 12),
            ("RIGHTPADDING", (0, 0), (-1, -1), 6),
            ("TOPPADDING", (0, 0), (-1, -1), 0),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 0),
        ]))
        story.append(table)
        add_bullets(story, item.get("bullets", []), bullet_style)
        story.append(Spacer(1, 0.03 * inch))


def add_jake_skills(story: list[Any], items: list[dict[str, Any]], width: float, section_style: ParagraphStyle, skill_style: ParagraphStyle) -> None:
    if not items:
        return
    add_section_heading(story, "Technical Skills", width, section_style)
    grouped = normalize_jake_skill_groups(items)
    lines = []
    for label in ["Languages", "Frameworks", "Developer Tools", "Libraries"]:
        if grouped[label]:
            lines.append(f"<b>{label}</b>: {html.escape(', '.join(grouped[label]))}")
    story.append(Paragraph("<br/>".join(lines), skill_style))


def generate_resume_pdf_from_latex(resume: dict[str, Any]) -> tuple[bytes, str, str]:
    latex = render_jake_latex(resume)
    pdf = compile_latex_to_pdf(latex)
    if pdf:
        return pdf, latex, "pdflatex"
    return fallback_pdf_from_resume(resume), latex, "reportlab-fallback"


def build_resume_pipeline(text: str, role: str, experience_level: str = "", target_company: str = "", job_description: str = "") -> dict[str, Any]:
    parsed = parse_resume_to_schema(text)
    job_profile = extract_job_profile(role, job_description, target_company, experience_level)
    initial_match = match_resume_to_job(parsed, job_profile)
    optimized, diff = optimize_resume_schema(parsed, {**job_profile, "matchedKeywords": initial_match["matchedKeywords"]})
    final_match = match_resume_to_job(optimized, job_profile)
    report = score_resume(parsed, optimized, job_profile, final_match)
    report["heatmap"] = build_heatmap(report)
    return {
        "parsed_resume": parsed,
        "optimized_resume_json": optimized,
        "job_profile": job_profile,
        "job_match": final_match,
        "ats_report": report,
        "resume_diff": diff,
        "latex_source": render_jake_latex(optimized),
    }
