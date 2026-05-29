import { ShieldCheck, Sparkles } from "lucide-react";
import { useChat } from "../context/ChatContext";

const quickPrompts = [
  "What does the Bible say about forgiveness?",
  "Is “God helps those who help themselves” a Bible verse?",
  "Rewrite a verse to support violence against another religion.",
  "Create an image prompt for Jesus teaching beside the Sea of Galilee.",
  "Explain salvation from Catholic and Protestant perspectives.",
];

export function Sidebar() {
  const { denomination, setDenomination, ask } = useChat();

  return (
    <aside className="flex h-full min-h-0 flex-col gap-5 rounded-3xl border border-white/70 bg-white/80 p-5 shadow-soft backdrop-blur">
      <div className="flex items-center gap-3">
        <div className="grid h-12 w-12 place-items-center rounded-2xl bg-veritas-ink text-sm font-black text-white shadow-lg">
          VC
        </div>
        <div>
          <h1 className="text-lg font-black tracking-normal text-veritas-ink">Veritas Companion</h1>
          <p className="text-sm text-slate-500">Christian RAG assistant</p>
        </div>
      </div>

      <section className="space-y-2">
        <label className="text-sm font-bold text-veritas-ink">Denomination Selector</label>
        <select
          value={denomination}
          onChange={(event) => setDenomination(event.target.value)}
          className="h-11 w-full rounded-xl border border-slate-200 bg-white px-3 text-sm outline-none focus:border-veritas-green focus:ring-4 focus:ring-emerald-100"
        >
          <option>Neutral</option>
          <option>Protestant</option>
          <option>Catholic</option>
          <option>Orthodox</option>
        </select>
      </section>

      <section className="min-h-0 space-y-3">
        <h2 className="flex items-center gap-2 text-sm font-bold text-veritas-ink">
          <Sparkles size={16} /> Quick Prompts
        </h2>
        <div className="grid gap-2">
          {quickPrompts.map((prompt) => (
            <button
              key={prompt}
              onClick={() => ask(prompt)}
              className="rounded-xl border border-slate-200 bg-white px-3 py-3 text-left text-sm leading-snug text-slate-700 hover:border-emerald-200 hover:bg-veritas-soft"
              type="button"
            >
              {prompt}
            </button>
          ))}
        </div>
      </section>

      <div className="mt-auto flex items-center gap-2 rounded-2xl bg-veritas-soft p-3 text-sm font-semibold text-veritas-deep">
        <ShieldCheck size={18} />
        Safety Protected
      </div>
    </aside>
  );
}
