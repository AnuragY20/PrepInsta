import { useEffect, useState } from "react";
import { api } from "../api/client.js";
import Card from "../components/Card.jsx";
import { ScoreTrend, TopicBars } from "../components/ChartPanel.jsx";
import MetricCard from "../components/MetricCard.jsx";

const demo = {
  average_score: 0,
  sessions: 0,
  streak: 0,
  trend: [],
  topic_scores: [],
  weak_topics: [],
};

export default function Analytics() {
  const [summary, setSummary] = useState(demo);
  const [history, setHistory] = useState([]);

  useEffect(() => {
    api.get("/analytics/summary").then(({ data }) => setSummary(data)).catch(() => setSummary(demo));
    api.get("/interviews/history").then(({ data }) => setHistory(data)).catch(() => setHistory([]));
  }, []);

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Header section */}
      <div className="border-b border-white/[0.04] pb-6">
        <p className="section-label">Analytics</p>
        <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-white lg:text-4xl">
          Performance Intelligence
        </h1>
        <p className="mt-2 text-sm text-slate-400 max-w-xl font-medium leading-6">
          Review historical metrics, track answer quality over time, and map domain competencies.
        </p>
      </div>

      {/* Metrics Row */}
      <div className="grid gap-4 md:grid-cols-3">
        <MetricCard label="Average Accuracy" value={`${summary.average_score}%`} detail="Mean mock answer rating" />
        <MetricCard label="Total Attempts" value={summary.sessions} detail="Evaluations stored in database" />
        <MetricCard label="Consistency Streak" value={`${summary.streak}d`} detail="Practice rhythm streak" />
      </div>

      {/* Charts Grid */}
      <div className="grid gap-5 lg:grid-cols-2">
        <ScoreTrend data={summary.trend} />
        <TopicBars data={summary.topic_scores} />
      </div>

      {/* Detailed History Card */}
      <Card className="p-6">
        <p className="section-label">Practice History</p>
        <h2 className="mt-3 text-lg font-bold text-white mb-6">Historical Evaluations</h2>
        
        <div className="grid gap-3">
          {history.length ? (
            history.map((item) => (
              <div key={item.id} className="grid gap-4 rounded-lg border border-white/[0.04] bg-slate-950/40 p-4 md:grid-cols-[1fr_auto] md:items-center">
                <div>
                  <div className="flex items-center gap-2">
                    <span className="text-[9px] font-bold tracking-wider text-slate-500 uppercase bg-slate-950 px-2 py-0.5 rounded border border-white/5">
                      {item.topic}
                    </span>
                    <span className="text-[10px] text-slate-500">{new Date(item.created_at || Date.now()).toLocaleDateString()}</span>
                  </div>
                  <p className="mt-2.5 text-xs font-semibold text-slate-200 leading-5">{item.question}</p>
                </div>
                <div className="flex items-baseline gap-2 justify-end shrink-0">
                  <span className="text-3xl font-bold text-white">{item.score}</span>
                  <span className="text-[10px] text-slate-500 font-semibold">/100</span>
                </div>
              </div>
            ))
          ) : (
            <p className="text-xs text-slate-500 py-6 text-center font-medium">No saved mock evaluations found.</p>
          )}
        </div>
      </Card>
    </div>
  );
}
