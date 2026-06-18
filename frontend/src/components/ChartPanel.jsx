import { Area, AreaChart, Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import Card from "./Card.jsx";

export function ScoreTrend({ data }) {
  return (
    <Card className="min-h-[340px]">
      <p className="section-label">Trajectory</p>
      <h3 className="mt-3 text-2xl font-black">Score momentum</h3>
      <div className="mt-8 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <AreaChart data={data}>
            <defs>
              <linearGradient id="scoreGradient" x1="0" y1="0" x2="0" y2="1">
                <stop offset="5%" stopColor="#7dd3fc" stopOpacity={0.5} />
                <stop offset="95%" stopColor="#7dd3fc" stopOpacity={0} />
              </linearGradient>
            </defs>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis dataKey="name" stroke="rgba(255,255,255,0.35)" fontSize={12} />
            <YAxis stroke="rgba(255,255,255,0.35)" fontSize={12} />
            <Tooltip contentStyle={{ background: "#090b10", border: "1px solid rgba(255,255,255,0.12)", borderRadius: 16 }} />
            <Area type="monotone" dataKey="score" stroke="#7dd3fc" fill="url(#scoreGradient)" strokeWidth={3} />
          </AreaChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}

export function TopicBars({ data }) {
  return (
    <Card className="min-h-[340px]">
      <p className="section-label">Skill Map</p>
      <h3 className="mt-3 text-2xl font-black">Topic performance</h3>
      <div className="mt-8 h-56">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart data={data}>
            <CartesianGrid stroke="rgba(255,255,255,0.06)" vertical={false} />
            <XAxis dataKey="topic" stroke="rgba(255,255,255,0.35)" fontSize={12} />
            <YAxis stroke="rgba(255,255,255,0.35)" fontSize={12} />
            <Tooltip contentStyle={{ background: "#090b10", border: "1px solid rgba(255,255,255,0.12)", borderRadius: 16 }} />
            <Bar dataKey="score" radius={[10, 10, 0, 0]} fill="#e5f6ff" />
          </BarChart>
        </ResponsiveContainer>
      </div>
    </Card>
  );
}
