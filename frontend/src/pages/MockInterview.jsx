import { Send, Sparkles } from "lucide-react";
import { useState } from "react";
import { api, getErrorMessage } from "../api/client.js";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import { useToast } from "../context/ToastContext.jsx";

export default function MockInterview() {
  const toast = useToast();
  const [settings, setSettings] = useState({ role: "Frontend Engineer", topics: "React,System Design,Behavioral", difficulty: "mid", count: 5 });
  const [questions, setQuestions] = useState([]);
  const [active, setActive] = useState(null);
  const [answer, setAnswer] = useState("");
  const [evaluation, setEvaluation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function generate() {
    setLoading(true);
    setError("");
    setEvaluation(null);
    try {
      toast.info("Generating adaptive interview questions...");
      const payload = { ...settings, topics: settings.topics.split(",").map((item) => item.trim()).filter(Boolean), count: Number(settings.count) };
      const { data } = await api.post("/interviews/questions", payload);
      setQuestions(data);
      setActive(data[0]);
      toast.success("Questions generated successfully!");
    } catch (err) {
      const errMsg = getErrorMessage(err);
      setError(errMsg);
      toast.error(`Failed to generate questions: ${errMsg}`);
    } finally {
      setLoading(false);
    }
  }

  async function evaluate() {
    if (!active) return;
    setLoading(true);
    setError("");
    try {
      toast.info("Evaluating answer using AI model...");
      const { data } = await api.post("/interviews/evaluate", {
        question: active.question,
        answer,
        topic: active.topic,
        difficulty: active.difficulty,
      });
      setEvaluation(data);
      setAnswer("");
      if (data.valid === false) {
        toast.error("Answer rejected: please provide a meaningful response.");
      } else {
        toast.success("Answer evaluated successfully!");
      }
    } catch (err) {
      const errMsg = getErrorMessage(err);
      setError(errMsg);
      toast.error(`Evaluation failed: ${errMsg}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header section */}
      <div className="border-b border-white/[0.04] pb-6">
        <p className="section-label">Mock Interview</p>
        <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-white lg:text-4xl">
          AI Interview Studio
        </h1>
        <p className="mt-2 text-sm text-slate-400 max-w-xl font-medium leading-6">
          Calibrate difficulty and topics to experience adaptive questions. Speak or type your answers to receive instant, metrics-driven feedback.
        </p>
      </div>

      <div className="grid gap-6 xl:grid-cols-[0.85fr_1.15fr]">
        {/* Left Column: Session Setup */}
        <div className="space-y-6">
          <Card className="p-6">
            <h2 className="text-base font-bold text-white">Session Setup</h2>
            <p className="text-xs text-slate-400 mt-1 leading-5">Fine-tune details before simulating.</p>
            
            <div className="mt-6 grid gap-4">
              <div>
                <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Target Job Role</label>
                <input className="field mt-1.5 h-10 text-xs" value={settings.role} onChange={(e) => setSettings({ ...settings, role: e.target.value })} />
              </div>
              
              <div>
                <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Topics (comma-separated)</label>
                <input className="field mt-1.5 h-10 text-xs" value={settings.topics} onChange={(e) => setSettings({ ...settings, topics: e.target.value })} />
              </div>

              <div className="grid gap-4 sm:grid-cols-2">
                <div>
                  <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Difficulty</label>
                  <select className="field mt-1.5 h-10 text-xs" value={settings.difficulty} onChange={(e) => setSettings({ ...settings, difficulty: e.target.value })}>
                    <option value="junior">Junior</option>
                    <option value="mid">Mid-Level</option>
                    <option value="senior">Senior</option>
                  </select>
                </div>
                
                <div>
                  <label className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Questions</label>
                  <input className="field mt-1.5 h-10 text-xs" type="number" min="1" max="10" value={settings.count} onChange={(e) => setSettings({ ...settings, count: e.target.value })} />
                </div>
              </div>

              <Button className="mt-2 h-10 text-xs font-semibold px-6 bg-accent-indigo hover:bg-accent-indigo/90 text-white" onClick={generate} disabled={loading}>
                <Sparkles size={14} /> {loading ? "Generating Round..." : "Generate Interview"}
              </Button>
            </div>

            {error ? <p className="mt-4 rounded-lg border border-accent-rose/10 bg-accent-rose/10 p-3 text-xs text-accent-rose">{error}</p> : null}

            {questions.length > 0 && (
              <div className="mt-8 border-t border-white/[0.04] pt-6">
                <h3 className="text-xs uppercase font-bold text-slate-500 tracking-wider mb-4">Question Checklist</h3>
                <div className="grid gap-2 max-h-96 overflow-y-auto pr-1">
                  {questions.map((question, index) => (
                    <button
                      key={question.id}
                      onClick={() => {
                        setActive(question);
                        setEvaluation(null);
                        setAnswer("");
                      }}
                      className={`rounded-lg border p-4 text-left transition-all ${
                        active?.id === question.id
                          ? "border-accent-indigo bg-accent-indigo/[0.03]"
                          : "border-white/[0.04] bg-slate-950/40 hover:bg-slate-950/70"
                      }`}
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-[9px] font-bold tracking-wider text-slate-500 uppercase">{question.topic}</span>
                        <span className="text-[10px] text-slate-400 font-bold">#0{index + 1}</span>
                      </div>
                      <p className="mt-2 line-clamp-2 text-xs leading-5 text-slate-300 font-semibold">{question.question}</p>
                    </button>
                  ))}
                </div>
              </div>
            )}
          </Card>
        </div>

        {/* Right Column: AI Simulator View */}
        <Card className="min-h-[620px] p-6 flex flex-col justify-between">
          {active ? (
            <div className="space-y-6 flex-1 flex flex-col justify-between">
              <div>
                <span className="text-[10px] font-bold tracking-wider text-slate-500 uppercase bg-slate-950 px-2 py-0.5 rounded border border-white/5 w-fit block">
                  {active.topic}
                </span>
                <h2 className="mt-4 text-xl font-bold leading-8 text-white">{active.question}</h2>
                
                <textarea
                  className="field mt-8 min-h-60 text-xs leading-5 p-4 resize-none"
                  placeholder="Type your structured engineering notes or answer here. State facts clearly, highlight trade-offs, and state your final recommendation..."
                  value={answer}
                  onChange={(e) => setAnswer(e.target.value)}
                />
                
                <Button
                  className="mt-4 h-10 text-xs font-semibold px-6 bg-slate-100 hover:bg-white text-slate-950"
                  onClick={evaluate}
                  disabled={loading || answer.trim().length < 5}
                >
                  <Send size={13} /> {loading ? "Evaluating Answer..." : "Evaluate Answer"}
                </Button>
              </div>

              {evaluation && (
                <div className={`mt-8 rounded-xl border p-6 space-y-5 animate-slideUp ${evaluation.valid === false ? "border-accent-rose/20 bg-accent-rose/5" : "border-white/[0.04] bg-slate-950/80"}`}>
                  <div className="flex items-center justify-between border-b border-white/[0.04] pb-4">
                    <div>
                      <h3 className="text-sm font-bold text-white">{evaluation.valid === false ? "Answer Rejected" : "Evaluation Score"}</h3>
                      <p className="text-[10px] text-slate-400 mt-1 font-medium">
                        {evaluation.valid === false ? "Quality checks run before AI scoring" : "Calibrated against role requirements"}
                      </p>
                    </div>
                    <p className="text-4xl font-extrabold text-white">{evaluation.score}</p>
                  </div>
                  
                  <p className="text-xs leading-6 text-slate-300 font-medium">{evaluation.feedback}</p>

                  {evaluation.category_scores ? (
                    <div className="grid gap-2 sm:grid-cols-5">
                      {Object.entries(evaluation.category_scores).map(([key, value]) => (
                        <div key={key} className="rounded-lg border border-white/[0.04] bg-slate-950/50 p-3">
                          <p className="text-base font-bold text-white">{value}</p>
                          <p className="mt-1 text-[9px] uppercase tracking-wider text-slate-500">{key.replaceAll("_", " ")}</p>
                        </div>
                      ))}
                    </div>
                  ) : null}
                  
                  <div className="grid gap-5 md:grid-cols-2 pt-2">
                    <div>
                      <p className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Strengths Detected</p>
                      <ul className="mt-3 space-y-2 text-xs text-slate-400 font-medium">
                        {evaluation.strengths.map((item, idx) => (
                          <li key={idx} className="flex items-start gap-2 leading-5">
                            <span className="text-accent-emerald text-sm shrink-0 leading-none">✓</span> {item}
                          </li>
                        ))}
                      </ul>
                    </div>
                    <div>
                      <p className="text-[10px] uppercase font-bold text-slate-500 tracking-wider">Key Gaps to Fix</p>
                      <ul className="mt-3 space-y-2 text-xs text-slate-400 font-medium">
                        {evaluation.improvements.map((item, idx) => (
                          <li key={idx} className="flex items-start gap-2 leading-5">
                            <span className="text-accent-rose text-sm shrink-0 leading-none">⚡</span> {item}
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ) : (
            <div className="grid h-full place-items-center text-center py-20">
              <div>
                <Sparkles className="mx-auto text-slate-600 mb-4" size={32} />
                <h3 className="text-sm font-bold text-white">No active simulation</h3>
                <p className="text-xs text-slate-500 mt-1 max-w-xs mx-auto leading-5">
                  Select your targeted topics on the setup panel and click generate to launch your simulator.
                </p>
              </div>
            </div>
          )}
        </Card>
      </div>
    </div>
  );
}
