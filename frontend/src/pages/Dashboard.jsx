import { BarChart3, Clock, Flame, Trophy } from "lucide-react";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client.js";
import Button from "../components/Button.jsx";
import Card from "../components/Card.jsx";
import { ScoreTrend, TopicBars } from "../components/ChartPanel.jsx";
import EmptyState from "../components/EmptyState.jsx";
import MetricCard from "../components/MetricCard.jsx";

const fallback = {
  average_score: 84,
  sessions: 12,
  streak: 5,
  trend: [
    { name: "Run 1", score: 68 },
    { name: "Run 2", score: 73 },
    { name: "Run 3", score: 79 },
    { name: "Run 4", score: 84 },
  ],
  topic_scores: [
    { topic: "React", score: 88 },
    { topic: "System", score: 76 },
    { topic: "Behavior", score: 91 },
  ],
  weak_topics: [{ topic: "System", score: 76 }],
};

export default function Dashboard() {
  const [summary, setSummary] = useState(fallback);

  useEffect(() => {
    api.get("/analytics/summary")
      .then(({ data }) => setSummary(data))
      .catch(() => setSummary(fallback));
  }, []);

  const hasSessions = summary.sessions > 0;

  return (
    <div className="space-y-8 animate-fadeIn">
      {/* Top Header Section */}
      <div className="flex flex-col justify-between gap-6 border-b border-white/[0.04] pb-6 lg:flex-row lg:items-end">
        <div>
          <p className="section-label">Dashboard</p>
          <h1 className="mt-3 text-3xl font-extrabold tracking-tight text-white lg:text-4xl">
            Interview Command Center
          </h1>
          <p className="mt-2 text-sm text-slate-400 max-w-xl font-medium leading-6">
            Track your role readiness, analyze performance momentum, and launch adaptive simulator sessions.
          </p>
        </div>
        <Link to="/app/interview">
          <Button className="h-10 text-xs font-semibold px-6 bg-slate-100 hover:bg-white text-slate-950">
            Start Mock Round
          </Button>
        </Link>
      </div>

      {/* Metrics Row */}
      <div className="grid gap-4 md:grid-cols-3">
        <MetricCard icon={Trophy} label="Average Score" value={`${summary.average_score}%`} detail="Mean assessment across all rounds" />
        <MetricCard icon={Clock} label="Total Sessions" value={summary.sessions} detail="Evaluated practice attempts saved" />
        <MetricCard icon={Flame} label="Practice Streak" value={`${summary.streak}d`} detail="Consistent learning rhythm" />
      </div>

      {/* Charts Row */}
      <div className="grid gap-5 lg:grid-cols-2">
        {hasSessions ? (
          <ScoreTrend data={summary.trend} />
        ) : (
          <EmptyState title="No practice history yet" text="Complete a mock round to view your assessment trajectory." />
        )}
        <TopicBars data={summary.topic_scores.length ? summary.topic_scores : fallback.topic_scores} />
      </div>

      {/* Action Gaps / Insights */}
      <div className="grid gap-5 lg:grid-cols-3">
        <Card className="lg:col-span-2 p-6">
          <p className="section-label">Next Focus Area</p>
          <h2 className="mt-3 text-lg font-bold text-white">Targeted Weakness Analysis</h2>
          <p className="text-xs text-slate-400 mt-1">We benchmarked these categories below 80% based on feedback.</p>
          
          <div className="mt-6 grid gap-4 sm:grid-cols-3">
            {(summary.weak_topics.length ? summary.weak_topics : fallback.weak_topics).map((item) => (
              <div key={item.topic} className="rounded-lg border border-white/[0.04] bg-slate-950/80 p-4">
                <p className="text-xs font-bold text-slate-300">{item.topic}</p>
                <div className="flex items-baseline gap-2 mt-2">
                  <span className="text-2xl font-bold text-white">{item.score}%</span>
                  <span className="text-[10px] text-accent-rose font-medium">Critical</span>
                </div>
                <p className="mt-3 text-[10px] leading-5 text-slate-500 font-medium">
                  Needs depth, clear trade-offs, and metrics.
                </p>
              </div>
            ))}
          </div>
        </Card>

        <Card className="p-6 flex flex-col justify-between">
          <div>
            <div className="rounded-lg border border-white/5 bg-white/[0.02] p-2.5 text-slate-400 inline-block">
              <BarChart3 size={16} />
            </div>
            <h3 className="mt-5 text-base font-bold text-white">ATS Readiness Calibration</h3>
            <p className="mt-2 text-xs leading-5 text-slate-400 font-medium">
              Your comprehensive score calibrates automatically as soon as resume analysis and interview metrics are registered.
            </p>
          </div>
          <Link to="/app/resume" className="mt-6 text-xs text-white hover:text-accent-indigo font-semibold flex items-center gap-1.5 transition">
            Optimize Resume →
          </Link>
        </Card>
      </div>
    </div>
  );
}
