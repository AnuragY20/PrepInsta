import { motion } from "framer-motion";
import { Activity, ArrowRight, Crosshair, Download, FileDown, Gauge, MapPin, Rocket, ShieldCheck, Sparkles, UploadCloud, Wand2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, getErrorMessage } from "../api/client.js";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import { useToast } from "../context/ToastContext.jsx";

const roles = ["Frontend Engineer", "Software Engineer Intern", "Frontend Developer", "Backend Developer", "Full Stack Developer", "AI/ML Engineer", "Java Developer", "Data Analyst"];
const experienceLevels = ["Fresher", "Intern", "Junior", "Mid-Level", "Senior"];

function ScoreRing({ score = 0, label = "ATS Score" }) {
  const radius = 54;
  const circumference = 2 * Math.PI * radius;
  const offset = circumference - (score / 100) * circumference;
  return (
    <div className="relative grid place-items-center">
      <svg className="h-36 w-36 -rotate-90">
        <circle cx="72" cy="72" r={radius} stroke="rgba(255,255,255,0.03)" strokeWidth="10" fill="none" />
        <motion.circle
          cx="72"
          cy="72"
          r={radius}
          stroke="#6366f1"
          strokeWidth="10"
          strokeLinecap="round"
          fill="none"
          strokeDasharray={circumference}
          initial={{ strokeDashoffset: circumference }}
          animate={{ strokeDashoffset: offset }}
          transition={{ duration: 1.2, ease: "easeOut" }}
        />
      </svg>
      <div className="absolute text-center">
        <p className="text-4xl font-extrabold text-white">{score}</p>
        <p className="text-[9px] uppercase tracking-widest text-slate-500 mt-1 font-semibold">{label}</p>
      </div>
    </div>
  );
}

function Chip({ children, tone = "default" }) {
  const styles = {
    default: "bg-white/5 border border-white/5 text-slate-300",
    blue: "bg-accent-sky/10 border border-accent-sky/10 text-accent-sky",
    red: "bg-accent-rose/10 border border-accent-rose/10 text-accent-rose",
    green: "bg-accent-emerald/10 border border-accent-emerald/10 text-accent-emerald",
  };
  return <span className={`rounded-md px-2.5 py-1 text-[11px] font-semibold ${styles[tone]}`}>{children}</span>;
}

function Skeleton() {
  return (
    <div className="grid gap-5">
      {[1, 2, 3].map((item) => (
        <Card key={item} className="h-32 skeleton-loader p-6 flex flex-col justify-between">
          <div className="h-3 w-1/4 bg-slate-800 rounded"></div>
          <div className="space-y-2">
            <div className="h-3 w-full bg-slate-800 rounded"></div>
            <div className="h-3 w-5/6 bg-slate-800 rounded"></div>
          </div>
        </Card>
      ))}
    </div>
  );
}

function resume_json_preview(resume) {
  if (!resume) return "";
  const lines = [];
  const personal = resume.personalInfo || {};
  if (personal.name) lines.push(personal.name);
  const contact = [personal.phone, personal.email, personal.location].filter(Boolean).join(" | ");
  if (contact) lines.push(contact);
  if (resume.summary) lines.push("", "SUMMARY", resume.summary);
  [
    ["EDUCATION", resume.education || [], "school"],
    ["EXPERIENCE", resume.experience || [], "company"],
    ["PROJECTS", resume.projects || [], "name"],
  ].forEach(([heading, items, titleKey]) => {
    if (!items.length) return;
    lines.push("", heading);
    items.forEach((item) => {
      lines.push([item[titleKey], item.dates].filter(Boolean).join("   "));
      const subtitle = item.degree || item.title || (item.technologies || []).join(", ");
      if (subtitle) lines.push(subtitle);
      (item.bullets || []).forEach((bullet) => lines.push(`• ${bullet}`));
    });
  });
  if (resume.skills?.length) {
    lines.push("", "TECHNICAL SKILLS");
    resume.skills.forEach((category) => lines.push(`${category.category}: ${(category.items || []).join(", ")}`));
  }
  return lines.join("\n");
}

export default function ResumeAnalysis() {
  const toast = useToast();
  const [file, setFile] = useState(null);
  const [role, setRole] = useState("Full Stack Developer");
  const [experienceLevel, setExperienceLevel] = useState("Fresher");
  const [targetCompany, setTargetCompany] = useState("");
  const [jobDescription, setJobDescription] = useState("");
  const [resume, setResume] = useState(null);
  const [loading, setLoading] = useState(false);
  const [boosting, setBoosting] = useState(false);
  const [isDragActive, setIsDragActive] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    api.get("/resumes/latest")
      .then(({ data }) => {
        setResume(data);
        if (data.job_role) setRole(data.job_role);
        if (data.experience_level) setExperienceLevel(data.experience_level);
        if (data.target_company) setTargetCompany(data.target_company);
        if (data.job_description) setJobDescription(data.job_description);
      })
      .catch(() => {});
  }, []);

  // Safe file validations client-side
  const handleFile = (selectedFile) => {
    if (!selectedFile) return;
    
    const allowedExtensions = ["pdf", "docx", "txt", "md"];
    const fileExtension = selectedFile.name.split(".").pop().toLowerCase();
    
    if (!allowedExtensions.includes(fileExtension)) {
      toast.error("Unsupported format. Please upload PDF, DOCX, TXT, or MD");
      return;
    }
    
    if (selectedFile.size > 5 * 1024 * 1024) {
      toast.error("File is too large. Max size is 5MB");
      return;
    }

    setFile(selectedFile);
    toast.info(`Selected file: ${selectedFile.name}`);
  };

  const onDragOver = (e) => {
    e.preventDefault();
    setIsDragActive(true);
  };

  const onDragLeave = () => {
    setIsDragActive(false);
  };

  const onDrop = (e) => {
    e.preventDefault();
    setIsDragActive(false);
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  };

  async function upload() {
    if (!file) return;
    setLoading(true);
    setError("");
    const form = new FormData();
    form.append("file", file);
    form.append("job_role", role);
    form.append("experience_level", experienceLevel);
    form.append("target_company", targetCompany);
    form.append("job_description", jobDescription);
    try {
      toast.info("Uploading resume and executing ATS parser...");
      const { data } = await api.post("/resumes/upload", form, { headers: { "Content-Type": "multipart/form-data" } });
      setResume(data);
      toast.success("Resume parsed successfully!");
    } catch (err) {
      const errMsg = getErrorMessage(err);
      setError(errMsg);
      toast.error(`Upload failed: ${errMsg}`);
    } finally {
      setLoading(false);
    }
  }

  async function optimize() {
    if (!resume?.id) return;
    setBoosting(true);
    setError("");
    try {
      toast.info("Optimizing resume bullet points and keywords...");
      const { data } = await api.post(`/resumes/${resume.id}/optimize`);
      setResume(data);
      toast.success("Resume optimized successfully!");
    } catch (err) {
      const errMsg = getErrorMessage(err);
      setError(errMsg);
      toast.error(`Optimization failed: ${errMsg}`);
    } finally {
      setBoosting(false);
    }
  }

  async function download(path, filename) {
    if (!resume?.id) return;
    try {
      toast.info(`Generating ${filename}...`);
      const { data } = await api.get(`/resumes/${resume.id}/${path}`, { responseType: "blob" });
      const url = URL.createObjectURL(data);
      const link = document.createElement("a");
      link.href = url;
      link.download = filename;
      link.click();
      URL.revokeObjectURL(url);
      toast.success(`Downloaded ${filename} successfully`);
    } catch (err) {
      toast.error(`Download failed: Could not generate PDF.`);
    }
  }

  const report = resume?.ats_report;
  const displayReport = useMemo(() => {
    if (!report) return null;
    if ("atsScore" in report) {
      return {
        score: report.atsScore,
        optimizedScore: report.atsScore,
        label: report.scoreLabel,
        jobRole: resume?.job_role,
        matchedKeywords: report.matchedKeywords || [],
        missingTechnical: report.missingKeywords || [],
        missingSoft: [],
        missingPhrases: [],
        recruiterImpression: report.atsScore,
        hiringProbability: Math.min(96, Math.max(20, report.atsScore + 2)),
        breakdown: report.breakdown || {},
        recommendations: report.recommendations || [],
        heatmap: report.heatmap || [],
      };
    }
    return {
      score: report.ats_score,
      optimizedScore: report.optimized_score,
      label: "",
      jobRole: report.job_role,
      matchedKeywords: report.matched_keywords || [],
      missingTechnical: report.missing_keywords?.technical || [],
      missingSoft: report.missing_keywords?.soft_skills || [],
      missingPhrases: report.missing_keywords?.ats_phrases || [],
      recruiterImpression: report.recruiter_impression_score,
      hiringProbability: report.hiring_probability,
      breakdown: report.breakdown || {},
      recommendations: [],
      heatmap: report.strength_heatmap || [],
    };
  }, [report, resume?.job_role]);
  const breakdownData = useMemo(() => {
    return Object.entries(displayReport?.breakdown || {}).map(([key, value]) => ({
      name: key.replaceAll("_", " "),
      score: value
    }));
  }, [displayReport]);
  const heatmap = displayReport?.heatmap || [];
  const diffItems = resume?.resume_diff || report?.improvement_suggestions || [];
  const grammarIssues = report?.grammar_issues || [];
  const recommendedSkills = report?.recommended_additions?.skills || displayReport?.missingTechnical || [];
  const recommendedProjects = report?.recommended_additions?.projects || displayReport?.recommendations?.map((item) => item.message) || [];
  const recommendedCertifications = report?.recommended_additions?.certifications || [];
  const topCompanies = report?.top_companies || [
    { name: targetCompany || "Target Company", fit: displayReport?.label || "Role-specific" },
    { name: "JD Match", fit: `${displayReport?.matchedKeywords?.length || 0} matched` },
    { name: "Template", fit: "Jake Resume" },
  ];
  const recruiterFeedback = report?.recruiter_feedback || `Evidence-based ${displayReport?.label || "ATS"} fit for ${resume?.job_role || role}. Missing keywords are shown as suggestions unless they are already supported by the resume.`;
  const originalExcerpt = report?.comparison?.original_excerpt || resume_json_preview(resume?.parsed_resume);
  const optimizedExcerpt = resume?.optimized_resume || report?.optimized_resume || resume_json_preview(resume?.optimized_resume_json);
  const addedKeywords = report?.comparison?.added_keywords || displayReport?.matchedKeywords || [];

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header View */}
      <div className="flex flex-col justify-between gap-6 border-b border-white/[0.04] pb-6 xl:flex-row xl:items-end">
        <div>
          <p className="section-label">ATS + AI Resume Optimizer</p>
          <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-white lg:text-4xl">
            Engineer your resume for recruiter signal.
          </h1>
          <p className="mt-2 text-sm text-slate-400 max-w-xl font-medium leading-6">
            Parse, benchmark, repair, and regenerate an ATS-optimized profile. Boost alignment, close technical gaps, and export to PDF.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Button variant="ghost" onClick={() => download("report.pdf", "ats-report.pdf")} disabled={!resume?.id} className="h-9 text-xs px-4">
            <FileDown size={14} /> ATS Report
          </Button>
          <Button onClick={() => download("optimized.pdf", "ats-optimized-resume.pdf")} disabled={!resume?.id} className="h-9 text-xs px-4 bg-slate-100 hover:bg-white text-slate-950">
            <Download size={14} /> Resume PDF
          </Button>
          <Button variant="ghost" onClick={() => download("optimized.tex", "ats-optimized-resume.tex")} disabled={!resume?.id} className="h-9 text-xs px-4">
            <FileDown size={14} /> Resume TeX
          </Button>
        </div>
      </div>

      <div className="grid gap-6 xl:grid-cols-[0.8fr_1.2fr]">
        {/* Left Column: Upload and Target */}
        <div className="space-y-6">
          <Card className="p-6">
            <h2 className="text-base font-bold text-white">Upload & Target</h2>
            <p className="text-xs text-slate-400 mt-1 leading-5">Select your targeted role and upload your latest resume file.</p>
            
            <select className="field mt-5 h-11 text-xs" value={role} onChange={(event) => setRole(event.target.value)}>
              {roles.map((item) => <option key={item} value={item}>{item}</option>)}
            </select>

            <div className="mt-4 grid gap-3 sm:grid-cols-2">
              <div>
                <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Experience Level</label>
                <select className="field mt-1.5 h-11 text-xs" value={experienceLevel} onChange={(event) => setExperienceLevel(event.target.value)}>
                  {experienceLevels.map((item) => <option key={item} value={item}>{item}</option>)}
                </select>
              </div>
              <div>
                <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Target Company</label>
                <input className="field mt-1.5 h-11 text-xs" placeholder="Google, Amazon, Stripe..." value={targetCompany} onChange={(event) => setTargetCompany(event.target.value)} />
              </div>
            </div>

            <div className="mt-4">
              <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Job Description</label>
              <textarea
                className="field mt-1.5 min-h-28 resize-none text-xs leading-5"
                placeholder="Paste the JD here so ATS scoring and rewriting are specific to this role."
                value={jobDescription}
                onChange={(event) => setJobDescription(event.target.value)}
              />
            </div>

            <label
              onDragOver={onDragOver}
              onDragLeave={onDragLeave}
              onDrop={onDrop}
              className={`mt-4 grid cursor-pointer place-items-center rounded-xl border border-dashed p-8 text-center transition-all ${
                isDragActive 
                  ? "border-accent-indigo bg-accent-indigo/[0.02]" 
                  : "border-white/[0.04] bg-slate-950/60 hover:border-white/10 hover:bg-slate-950"
              }`}
            >
              <UploadCloud className="text-slate-500" size={30} />
              <span className="mt-4 text-xs font-semibold text-slate-200">
                {file ? file.name : "Drag & Drop or Click to Upload"}
              </span>
              <span className="mt-1 text-[10px] text-slate-500">PDF, DOCX, TXT, or MD (Max 5MB)</span>
              <input type="file" className="hidden" accept=".pdf,.docx,.txt,.md" onChange={(event) => handleFile(event.target.files?.[0])} />
            </label>

            <Button className="mt-4 w-full h-10 text-xs bg-accent-indigo text-white hover:bg-accent-indigo/90" onClick={upload} disabled={!file || loading}>
              {loading ? "Analyzing profile..." : "Analyze Resume"} <ArrowRight size={14} />
            </Button>

            {report ? (
              <div className="mt-6 grid place-items-center rounded-xl border border-white/[0.04] bg-slate-950/40 p-6">
                <ScoreRing score={displayReport.score} />
                <div className="mt-6 grid w-full grid-cols-2 gap-3">
                  <div className="rounded-lg border border-white/[0.04] bg-slate-950/80 p-4">
                    <p className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">Optimized</p>
                    <p className="mt-1 text-2xl font-bold text-slate-100">{displayReport.optimizedScore}</p>
                  </div>
                  <div className="rounded-lg border border-white/[0.04] bg-slate-950/80 p-4">
                    <p className="text-[10px] uppercase tracking-widest text-slate-500 font-bold">Band</p>
                    <p className="mt-1 text-2xl font-bold text-accent-emerald">{displayReport.label || `${displayReport.hiringProbability}%`}</p>
                  </div>
                </div>
              </div>
            ) : null}
            {error ? <p className="mt-4 rounded-lg border border-accent-rose/10 bg-accent-rose/10 p-3 text-xs text-accent-rose">{error}</p> : null}
          </Card>
        </div>

        {/* Right Column: Dashboard Details */}
        <div className="grid gap-6">
          {!resume && !loading ? (
            <Card className="grid min-h-[440px] place-items-center text-center p-8">
              <div>
                <div className="mx-auto rounded-xl border border-white/5 bg-white/[0.02] p-4 text-slate-400 w-fit mb-5">
                  <Sparkles size={24} />
                </div>
                <h2 className="text-lg font-bold text-white">Upload a resume to launch the ATS cockpit.</h2>
                <p className="mx-auto mt-2 max-w-sm text-xs leading-5 text-slate-400 font-medium">
                  We will benchmark your metrics, extract missing keywords, recommend alignments, and compile an optimized PDF download.
                </p>
              </div>
            </Card>
          ) : null}

          {loading ? <Skeleton /> : null}

          {report ? (
            <>
              {/* Metric Breakdown Row */}
              <div className="grid gap-4 md:grid-cols-3">
                <Card className="p-5 flex flex-col justify-between">
                  <div className="flex items-center justify-between text-slate-400">
                    <Gauge size={16} />
                    <span className="text-[10px] text-accent-indigo font-semibold bg-accent-indigo/10 px-2 py-0.5 rounded">Calibrated</span>
                  </div>
                  <div className="mt-5">
                    <p className="text-[9px] uppercase tracking-wider text-slate-500 font-bold">Recruiter Impression</p>
                    <p className="mt-1.5 text-3xl font-bold text-white">{displayReport.recruiterImpression}%</p>
                  </div>
                </Card>
                <Card className="p-5 flex flex-col justify-between">
                  <div className="flex items-center justify-between text-slate-400">
                    <Activity size={16} />
                  </div>
                  <div className="mt-5">
                    <p className="text-[9px] uppercase tracking-wider text-slate-500 font-bold">Keywords Matched</p>
                    <p className="mt-1.5 text-3xl font-bold text-white">{displayReport.matchedKeywords.length}</p>
                  </div>
                </Card>
                <Card className="p-5 flex flex-col justify-between">
                  <div className="flex items-center justify-between text-slate-400">
                    <ShieldCheck size={16} />
                  </div>
                  <div className="mt-5">
                    <p className="text-[9px] uppercase tracking-wider text-slate-500 font-bold">Targeted Role</p>
                    <p className="mt-1.5 text-base font-bold text-white truncate">{displayReport.jobRole}</p>
                  </div>
                </Card>
              </div>

              {/* Booster Call */}
              <Card className="p-6">
                <div className="flex flex-col justify-between gap-5 lg:flex-row lg:items-center">
                  <div>
                    <p className="section-label">One-Click Optimization</p>
                    <h2 className="mt-2 text-base font-bold text-white">Generate ATS Optimized Resume</h2>
                    <p className="mt-2 text-xs leading-5 text-slate-400 max-w-xl">
                      Rewrites weak bullet points, injects missing technical terms naturally, and updates syntax alignments to target a 90+ score.
                    </p>
                  </div>
                  <Button onClick={optimize} disabled={boosting} className="h-10 text-xs font-semibold px-5 bg-accent-indigo hover:bg-accent-indigo/90 text-white shadow-sm shrink-0">
                    <Wand2 size={14} /> {boosting ? "Optimizing Profile..." : "Optimize Resume"}
                  </Button>
                </div>
              </Card>

              {/* ATS Improvement Map — shows WHERE each suggestion applies */}
              {diffItems.length > 0 ? (
                <Card className="p-6">
                  <div className="flex items-center gap-2 mb-1">
                    <Crosshair className="text-accent-indigo" size={16} />
                    <p className="section-label text-accent-indigo">ATS Improvement Map</p>
                  </div>
                  <h3 className="mt-1 text-base font-bold text-white">Suggested Changes by Location</h3>
                  <p className="mt-1 text-xs text-slate-400 font-medium leading-5">Each improvement shows the exact section and bullet where it should be applied in your resume.</p>
                  <div className="mt-5 grid gap-3 max-h-[520px] overflow-y-auto pr-1">
                    {diffItems.map((sug, idx) => (
                      <div key={`sug-${idx}`} className="rounded-xl border border-white/[0.06] bg-slate-950/50 p-4 space-y-3">
                        <div className="flex items-center justify-between gap-3">
                          <div className="flex items-center gap-2">
                            <MapPin size={13} className="text-accent-sky shrink-0" />
                            <span className="text-[11px] font-bold text-accent-sky">{sug.location || sug.area || sug.section}</span>
                          </div>
                          <span className="text-[9px] font-bold tracking-wider uppercase text-slate-500 bg-white/[0.03] px-2 py-0.5 rounded">Change #{idx + 1}</span>
                        </div>
                        <div className="rounded-lg bg-accent-rose/[0.04] border border-accent-rose/10 px-3 py-2.5">
                          <p className="text-[10px] font-bold text-accent-rose/70 uppercase tracking-wider mb-1">Before</p>
                          <p className="text-[11px] leading-5 text-slate-300 font-medium">{sug.before || sug.original}</p>
                        </div>
                        <div className="rounded-lg bg-accent-emerald/[0.04] border border-accent-emerald/10 px-3 py-2.5">
                          <p className="text-[10px] font-bold text-accent-emerald/70 uppercase tracking-wider mb-1">After (Optimized)</p>
                          <p className="text-[11px] leading-5 text-slate-200 font-medium">{sug.after || sug.improved}</p>
                        </div>
                      </div>
                    ))}
                  </div>
                </Card>
              ) : null}

              {/* Keyword Gaps and Score Trajectories */}
              <div className="grid gap-6 xl:grid-cols-[1.2fr_0.8fr]">
                <Card className="p-6">
                  <p className="section-label font-bold">Section-wise Score</p>
                  <h3 className="mt-2 text-base font-bold text-white">Performance Metrics</h3>
                  <div className="mt-6 h-56">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart data={breakdownData}>
                        <CartesianGrid stroke="rgba(255,255,255,0.03)" vertical={false} />
                        <XAxis dataKey="name" stroke="rgba(255,255,255,0.25)" fontSize={9} interval={0} angle={-15} textAnchor="end" height={50} />
                        <YAxis stroke="rgba(255,255,255,0.25)" fontSize={10} />
                        <Tooltip contentStyle={{ background: "#090b10", border: "1px solid rgba(255,255,255,0.06)", borderRadius: 8, fontSize: 11 }} />
                        <Bar dataKey="score" fill="#6366f1" radius={[4, 4, 0, 0]} />
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </Card>

                <Card className="p-6">
                  <p className="section-label">Missing Keywords</p>
                  <h3 className="mt-2 text-base font-bold text-white">Role Gaps to Close</h3>
                  <div className="mt-5 space-y-4">
                    <div>
                      <p className="mb-2 text-[10px] font-bold text-slate-400">Technical Skills</p>
                      <div className="flex flex-wrap gap-1.5">{displayReport.missingTechnical.map((item) => <Chip key={item} tone="red">{item}</Chip>)}</div>
                    </div>
                    <div>
                      <p className="mb-2 text-[10px] font-bold text-slate-400">Soft Skills</p>
                      <div className="flex flex-wrap gap-1.5">{displayReport.missingSoft.map((item) => <Chip key={item} tone="blue">{item}</Chip>)}</div>
                    </div>
                    <div>
                      <p className="mb-2 text-[10px] font-bold text-slate-400">ATS Phrases</p>
                      <div className="flex flex-wrap gap-1.5">{displayReport.missingPhrases.map((item) => <Chip key={item}>{item}</Chip>)}</div>
                    </div>
                  </div>
                </Card>
              </div>

              {/* Grammar fixes & Recommendations */}
              <div className="grid gap-6 xl:grid-cols-2">
                <Card className="p-6">
                  <p className="section-label">Spelling & Grammar</p>
                  <h3 className="mt-2 text-base font-bold text-white">Inline Repair Suggestions</h3>
                  <div className="mt-5 grid gap-3 max-h-80 overflow-y-auto pr-1">
                    {grammarIssues.length === 0 ? (
                      <p className="rounded-lg border border-white/[0.04] bg-slate-950/40 p-4 text-xs text-slate-400">
                        Structured parser found no spelling-specific issues. Use the recommendation panel for content gaps.
                      </p>
                    ) : grammarIssues.map((item, index) => (
                      <div key={`${item.before}-${index}`} className="rounded-lg border border-white/[0.04] bg-slate-950/40 p-4">
                        <span className="text-[10px] font-bold tracking-wider text-slate-500 uppercase">{item.type}</span>
                        <p className="mt-2 text-xs font-semibold text-slate-200">
                          <span className="text-accent-rose line-through">{item.before}</span>
                          <span className="mx-2 text-slate-500">→</span>
                          <span className="text-accent-emerald">{item.after}</span>
                        </p>
                        <p className="mt-2 text-[10px] leading-5 text-slate-400 font-medium">{item.reason}</p>
                      </div>
                    ))}
                  </div>
                </Card>

                <Card className="p-6">
                  <p className="section-label">AI Recommendations</p>
                  <h3 className="mt-2 text-base font-bold text-white">Suggested Additions</h3>
                  <div className="mt-5 space-y-5">
                    <div>
                      <p className="mb-2 text-[10px] font-bold text-slate-400">Recommended Skills</p>
                      <div className="flex flex-wrap gap-1.5">{recommendedSkills.map((item) => <Chip key={item} tone="green">{item}</Chip>)}</div>
                    </div>
                    <div>
                      <p className="mb-2 text-[10px] font-bold text-slate-400">Suggested Project Scopes</p>
                      <div className="grid gap-2">
                        {recommendedProjects.map((item) => (
                          <p key={item} className="rounded-lg border border-white/[0.04] bg-slate-950/40 px-3.5 py-2.5 text-xs text-slate-300 font-medium leading-5">
                            {item}
                          </p>
                        ))}
                      </div>
                    </div>
                    <div>
                      <p className="mb-2 text-[10px] font-bold text-slate-400">Certifications</p>
                      <div className="flex flex-wrap gap-1.5">{recommendedCertifications.map((item) => <Chip key={item} tone="blue">{item}</Chip>)}</div>
                    </div>
                  </div>
                </Card>
              </div>

              {/* Recruiter Simulation */}
              <Card className="p-6">
                <p className="section-label">Recruiter Simulation</p>
                <h3 className="mt-2 text-lg font-bold text-white">Suitability Assessment</h3>
                <p className="mt-2 text-xs leading-6 text-slate-400 font-medium">{recruiterFeedback}</p>
                <div className="mt-6 grid gap-3 sm:grid-cols-3">
                  {topCompanies.map((company) => (
                    <div key={company.name} className="rounded-lg border border-white/[0.04] bg-slate-950/40 p-4">
                      <p className="text-xs font-bold text-slate-200">{company.name}</p>
                      <p className="mt-2 text-[10px] font-semibold text-accent-indigo bg-accent-indigo/10 px-2 py-0.5 w-fit rounded">
                        {company.fit} suitability
                      </p>
                    </div>
                  ))}
                </div>
              </Card>

              {/* Strength heatmap */}
              <Card className="p-6">
                <p className="section-label">Strength Heatmap</p>
                <div className="mt-5 grid gap-3 sm:grid-cols-3">
                  {heatmap.map((item) => (
                    <div key={item.label || item.section} className="rounded-lg border border-white/[0.04] bg-slate-950/40 p-4 flex flex-col justify-between">
                      <div className="flex items-center justify-between gap-3 text-xs">
                        <span className="font-semibold text-slate-200 truncate">{item.label || item.section}</span>
                        <span className="font-bold text-white shrink-0">{item.score}</span>
                      </div>
                      <div className="mt-3 h-1.5 rounded-full bg-slate-900 border border-white/5">
                        <div className="h-full rounded-full bg-accent-indigo" style={{ width: `${item.score}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              </Card>

              {/* Original vs Optimized Code View Side by Side */}
              <div className="grid gap-6 xl:grid-cols-2">
                <Card className="p-6">
                  <p className="section-label">Original Excerpt</p>
                  <pre className="resume-preview mt-4 h-96 overflow-auto rounded-xl border border-white/5 bg-slate-950/80 p-4">{originalExcerpt}</pre>
                </Card>
                <Card className="p-6 border-accent-indigo/20 shadow-glow">
                  <div className="flex items-center justify-between gap-3">
                    <p className="section-label text-accent-indigo">Optimized Excerpt</p>
                    <Rocket className="text-accent-indigo" size={14} />
                  </div>
                  <pre className="resume-preview mt-4 h-96 overflow-auto rounded-xl border border-accent-indigo/10 bg-slate-950/90 p-4 text-slate-200">{optimizedExcerpt}</pre>
                  <div className="mt-4 flex flex-wrap gap-1.5 pr-1">{addedKeywords.map((item) => <Chip key={item} tone="blue">{item}</Chip>)}</div>
                </Card>
              </div>
            </>
          ) : null}
        </div>
      </div>
    </div>
  );
}
