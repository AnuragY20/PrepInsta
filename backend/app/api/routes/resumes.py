from datetime import datetime, timezone

from fastapi import APIRouter, Depends, File, Form, HTTPException, Response, UploadFile, status

from app.core.database import get_database
from app.core.security import get_current_user
from app.models.mongo import object_id, serialize_doc
from app.services.ats_engine import ROLE_REQUIREMENTS, analyze_resume_for_role, create_resume_pdf
from app.services.resume_rebuild import build_resume_pipeline, generate_resume_pdf_from_latex
from app.services.resume_parser import extract_text_from_upload, summarize_resume

router = APIRouter()


@router.get("/roles")
async def resume_roles() -> dict:
    return {"roles": list(ROLE_REQUIREMENTS.keys())}


@router.post("/upload", status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    job_role: str = Form("Full Stack Developer"),
    experience_level: str = Form(""),
    target_company: str = Form(""),
    job_description: str = Form(""),
    current_user: dict = Depends(get_current_user),
) -> dict:
    suffix = (file.filename or "").lower().rsplit(".", 1)[-1] if "." in (file.filename or "") else ""
    allowed_suffixes = {"pdf", "docx", "txt", "md"}
    allowed_content_types = {
        "application/pdf",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "text/plain",
        "text/markdown",
        "application/octet-stream",
    }
    if file.content_type not in allowed_content_types and suffix not in allowed_suffixes:
        raise HTTPException(status_code=400, detail="Upload a PDF, DOCX, TXT, or Markdown resume")

    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Resume must be smaller than 5MB")

    text = extract_text_from_upload(file.filename or "resume.txt", content)
    analysis = summarize_resume(text)
    pipeline = build_resume_pipeline(text, job_role, experience_level, target_company, job_description)
    ats_report = pipeline["ats_report"]
    legacy_role = job_role if job_role in ROLE_REQUIREMENTS else "Full Stack Developer"
    legacy_report = analyze_resume_for_role(text, legacy_role)
    doc = {
        "user_id": current_user["id"],
        "filename": file.filename,
        "job_role": job_role,
        "experience_level": experience_level,
        "target_company": target_company,
        "job_description": job_description[:12000],
        "text": text[:20000],
        "parsed_resume": pipeline["parsed_resume"],
        "optimized_resume_json": pipeline["optimized_resume_json"],
        "job_profile": pipeline["job_profile"],
        "job_match": pipeline["job_match"],
        "resume_diff": pipeline["resume_diff"],
        "latex_source": pipeline["latex_source"],
        "analysis": analysis,
        "ats_report": ats_report,
        "legacy_ats_report": legacy_report,
        "optimized_resume": resume_json_to_preview(pipeline["optimized_resume_json"]),
        "optimized_score": ats_report["atsScore"],
        "resume_versions": [
            {"type": "original", "resume": pipeline["parsed_resume"], "created_at": datetime.now(timezone.utc)},
            {"type": "optimized", "resume": pipeline["optimized_resume_json"], "created_at": datetime.now(timezone.utc)},
        ],
        "created_at": datetime.now(timezone.utc),
    }
    result = await get_database().resumes.insert_one(doc)
    doc["_id"] = result.inserted_id
    
    # Save the original file content to disk
    import os
    from pathlib import Path
    resumes_dir = Path("local_data/resumes")
    resumes_dir.mkdir(parents=True, exist_ok=True)
    file_ext = (file.filename or "").lower().rsplit(".", 1)[-1] if "." in (file.filename or "") else "pdf"
    original_path = resumes_dir / f"{result.inserted_id}.{file_ext}"
    original_path.write_bytes(content)
    
    # Store path in database
    await get_database().resumes.update_one(
        {"_id": result.inserted_id},
        {"$set": {"original_file_path": str(original_path)}}
    )
    doc["original_file_path"] = str(original_path)
    
    return serialize_doc(doc)


@router.get("/latest")
async def latest_resume(current_user: dict = Depends(get_current_user)) -> dict:
    doc = await get_database().resumes.find_one({"user_id": current_user["id"]}, sort=[("created_at", -1)])
    if not doc:
        raise HTTPException(status_code=404, detail="No resume uploaded yet")
    return serialize_doc(doc)


@router.post("/{resume_id}/optimize")
async def optimize_resume(resume_id: str, current_user: dict = Depends(get_current_user)) -> dict:
    db = get_database()
    doc = await db.resumes.find_one({"_id": object_id(resume_id), "user_id": current_user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    pipeline = build_resume_pipeline(
        doc.get("text", ""),
        doc.get("job_role", "Full Stack Developer"),
        doc.get("experience_level", ""),
        doc.get("target_company", ""),
        doc.get("job_description", ""),
    )
    updates = {
        "parsed_resume": pipeline["parsed_resume"],
        "optimized_resume_json": pipeline["optimized_resume_json"],
        "job_profile": pipeline["job_profile"],
        "job_match": pipeline["job_match"],
        "resume_diff": pipeline["resume_diff"],
        "latex_source": pipeline["latex_source"],
        "ats_report": pipeline["ats_report"],
        "optimized_resume": resume_json_to_preview(pipeline["optimized_resume_json"]),
        "optimized_score": pipeline["ats_report"]["atsScore"],
        "resume_versions": [
            {"type": "original", "resume": pipeline["parsed_resume"], "created_at": doc.get("created_at", datetime.now(timezone.utc))},
            {"type": "optimized", "resume": pipeline["optimized_resume_json"], "created_at": datetime.now(timezone.utc)},
        ],
        "optimized_at": datetime.now(timezone.utc),
    }
    await db.resumes.update_one({"_id": object_id(resume_id), "user_id": current_user["id"]}, {"$set": updates})
    doc.update(updates)
    return serialize_doc(doc)


@router.get("/{resume_id}/optimized.pdf")
async def download_optimized_resume(resume_id: str, current_user: dict = Depends(get_current_user)) -> Response:
    doc = await get_database().resumes.find_one({"_id": object_id(resume_id), "user_id": current_user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    optimized_json = doc.get("optimized_resume_json")
    if optimized_json:
        pdf, latex_source, compiler = generate_resume_pdf_from_latex(optimized_json)
        if latex_source != doc.get("latex_source"):
            await get_database().resumes.update_one(
                {"_id": object_id(resume_id), "user_id": current_user["id"]},
                {"$set": {"latex_source": latex_source, "pdf_compiler": compiler}},
            )
    else:
        report = doc.get("legacy_ats_report") or analyze_resume_for_role(doc.get("text", ""), "Full Stack Developer")
        resume_text = doc.get("optimized_resume") or report["optimized_resume"]
        pdf = create_resume_pdf("ATS Optimized Resume", resume_text, report)
        
    filename = "ats-optimized-resume.pdf"
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{resume_id}/optimized.tex")
async def download_optimized_resume_tex(resume_id: str, current_user: dict = Depends(get_current_user)) -> Response:
    doc = await get_database().resumes.find_one({"_id": object_id(resume_id), "user_id": current_user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    latex_source = doc.get("latex_source")
    if not latex_source and doc.get("optimized_resume_json"):
        _, latex_source, _ = generate_resume_pdf_from_latex(doc["optimized_resume_json"])
    if not latex_source:
        raise HTTPException(status_code=404, detail="Generated LaTeX is not available")

    return Response(
        content=latex_source,
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": 'attachment; filename="ats-optimized-resume.tex"'},
    )


@router.get("/{resume_id}/report.pdf")
async def download_ats_report(resume_id: str, current_user: dict = Depends(get_current_user)) -> Response:
    doc = await get_database().resumes.find_one({"_id": object_id(resume_id), "user_id": current_user["id"]})
    if not doc:
        raise HTTPException(status_code=404, detail="Resume not found")

    report = doc.get("ats_report") or analyze_resume_for_role(doc.get("text", ""), doc.get("job_role", "Full Stack Developer"))
    if "atsScore" in report:
        report_text = "\n".join(
            [
                f"ATS REPORT FOR {doc.get('job_role', 'Selected Role')}",
                "",
                f"ATS Score: {report['atsScore']}/100 ({report['scoreLabel']})",
                f"Keyword Coverage: {report['keywordCoverage']}%",
                "",
                "WEIGHTED BREAKDOWN",
                "\n".join(f"- {key}: {value}/100" for key, value in report["breakdown"].items()),
                "",
                "MISSING KEYWORDS",
                ", ".join(report["missingKeywords"]) or "None",
                "",
                "RECOMMENDATIONS",
                "\n".join(f"- {item['type']}: {item['message']}" for item in report["recommendations"]),
            ]
        )
        pdf = create_resume_pdf("ATS Optimization Report", report_text, report)
        return Response(
            content=pdf,
            media_type="application/pdf",
            headers={"Content-Disposition": 'attachment; filename="ats-report.pdf"'},
        )
    report_text = "\n".join(
        [
            f"ATS REPORT FOR {doc.get('job_role', 'Selected Role')}",
            "",
            f"Current ATS Score: {report['ats_score']}/100",
            f"Optimized ATS Score: {report['optimized_score']}/100",
            f"Hiring Probability: {report['hiring_probability']}%",
            f"Recruiter Impression: {report['recruiter_impression_score']}%",
            "",
            "MISSING TECHNICAL KEYWORDS",
            ", ".join(report["missing_keywords"]["technical"]) or "None",
            "",
            "SECTION SUGGESTIONS",
            "\n".join(f"- {item['section']}: {item['suggestion']}" for item in report["section_suggestions"]),
            "",
            "RECRUITER FEEDBACK",
            report["recruiter_feedback"],
        ]
    )
    pdf = create_resume_pdf("ATS Optimization Report", report_text, report)
    return Response(
        content=pdf,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="ats-report.pdf"'},
    )


def resume_json_to_preview(resume: dict) -> str:
    lines: list[str] = []
    personal = resume.get("personalInfo", {})
    if personal.get("name"):
        lines.append(personal["name"])
    contact = " | ".join(part for part in [personal.get("phone"), personal.get("email"), personal.get("location")] if part)
    if contact:
        lines.append(contact)
    if resume.get("summary"):
        lines.extend(["", "SUMMARY", resume["summary"]])
    for heading, key, title_field in [
        ("EDUCATION", "education", "school"),
        ("EXPERIENCE", "experience", "company"),
        ("PROJECTS", "projects", "name"),
    ]:
        items = resume.get(key, [])
        if not items:
            continue
        lines.extend(["", heading])
        for item in items:
            left = item.get(title_field, "")
            right = item.get("dates", "")
            lines.append(f"{left}   {right}".strip())
            subtitle = item.get("degree") or item.get("title") or ", ".join(item.get("technologies", []))
            if subtitle:
                lines.append(subtitle)
            for bullet in item.get("bullets", []):
                lines.append(f"• {bullet}")
    if resume.get("skills"):
        lines.extend(["", "TECHNICAL SKILLS"])
        for category in resume["skills"]:
            lines.append(f"{category.get('category')}: {', '.join(category.get('items', []))}")
    return "\n".join(lines)
