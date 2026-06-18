import Card from "./Card.jsx";

export default function MetricCard({ label, value, detail, icon: Icon }) {
  return (
    <Card className="rounded-xl p-6">
      <div className="flex items-start justify-between gap-4">
        <div>
          <p className="text-[10px] uppercase tracking-[0.2em] font-semibold text-slate-500">{label}</p>
          <h3 className="mt-3 text-3xl font-bold tracking-tight text-white">{value}</h3>
          <p className="mt-2 text-xs text-slate-400 font-medium leading-5">{detail}</p>
        </div>
        {Icon ? (
          <div className="rounded-lg border border-white/5 bg-white/[0.02] p-2.5 text-slate-400 shrink-0">
            <Icon size={16} />
          </div>
        ) : null}
      </div>
    </Card>
  );
}
