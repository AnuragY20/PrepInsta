export default function Logo() {
  return (
    <div className="flex items-center gap-3">
      <div className="grid h-10 w-10 place-items-center rounded-2xl border border-white/10 bg-white text-sm font-black text-black shadow-glow">
        PP
      </div>
      <div>
        <p className="text-sm font-black uppercase tracking-[0.28em] text-white">PrismPrep</p>
        <p className="text-[10px] uppercase tracking-[0.32em] text-sky-200/60">AI Interview OS</p>
      </div>
    </div>
  );
}
