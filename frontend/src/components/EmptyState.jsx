import { Sparkles } from "lucide-react";
import Card from "./Card.jsx";

export default function EmptyState({ title, text }) {
  return (
    <Card className="text-center">
      <div className="mx-auto grid h-12 w-12 place-items-center rounded-2xl bg-sky-300/10 text-sky-200">
        <Sparkles size={22} />
      </div>
      <h3 className="mt-4 text-xl font-bold">{title}</h3>
      <p className="mx-auto mt-2 max-w-md text-sm leading-6 text-white/55">{text}</p>
    </Card>
  );
}
