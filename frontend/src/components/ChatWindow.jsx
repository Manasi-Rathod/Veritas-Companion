import { Send } from "lucide-react";
import { useEffect, useRef, useState } from "react";
import { useChat } from "../context/ChatContext";
import { MessageBubble } from "./MessageBubble";

export function ChatWindow() {
  const { messages, ask, isLoading, loadingStage } = useChat();
  const [draft, setDraft] = useState("");
  const bottomRef = useRef(null);

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loadingStage]);

  function submit(event) {
    event.preventDefault();
    ask(draft);
    setDraft("");
  }

  return (
    <section className="flex min-h-0 flex-1 flex-col overflow-hidden rounded-3xl border border-white/70 bg-white/85 shadow-soft backdrop-blur">
      <header className="border-b border-slate-200 bg-white/80 px-6 py-5">
        <div className="flex items-center justify-between gap-4">
          <div>
            <h2 className="text-xl font-black tracking-normal text-veritas-ink">Ask Veritas</h2>
            <p className="text-sm text-slate-500">Scripture-grounded, safety-checked, tradition-aware responses.</p>
          </div>
          <div className="rounded-full bg-emerald-50 px-3 py-1 text-xs font-bold text-emerald-700 ring-1 ring-emerald-100">
            Online
          </div>
        </div>
      </header>

      <div className="min-h-0 flex-1 space-y-5 overflow-y-auto bg-gradient-to-b from-white/30 to-slate-50/70 px-6 py-6">
        {messages.map((message) => (
          <MessageBubble key={message.id} message={message} />
        ))}
        {isLoading ? (
          <div className="flex justify-start">
            <div className="rounded-3xl rounded-bl-md border border-slate-200 bg-white px-5 py-4 shadow-sm">
              <div className="mb-3 flex gap-1">
                <span className="h-2 w-2 animate-bounce rounded-full bg-veritas-green"></span>
                <span className="h-2 w-2 animate-bounce rounded-full bg-veritas-green [animation-delay:120ms]"></span>
                <span className="h-2 w-2 animate-bounce rounded-full bg-veritas-green [animation-delay:240ms]"></span>
              </div>
              <p className="text-sm font-semibold text-slate-500">{loadingStage}</p>
            </div>
          </div>
        ) : null}
        <div ref={bottomRef} />
      </div>

      <form onSubmit={submit} className="border-t border-slate-200 bg-white p-4">
        <div className="flex gap-3 rounded-2xl border border-slate-200 bg-slate-50 p-2 focus-within:border-veritas-green focus-within:ring-4 focus-within:ring-emerald-100">
          <textarea
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                submit(event);
              }
            }}
            rows={2}
            className="min-h-12 flex-1 resize-none bg-transparent px-3 py-2 text-sm leading-6 outline-none"
            placeholder="Ask about Scripture, theology, denominations, safety edge cases, or Christian image prompts..."
          />
          <button
            type="submit"
            disabled={isLoading || !draft.trim()}
            className="inline-flex min-w-24 items-center justify-center gap-2 rounded-xl bg-veritas-green px-4 font-bold text-white hover:bg-veritas-deep disabled:cursor-not-allowed disabled:opacity-50"
          >
            <Send size={16} /> Send
          </button>
        </div>
      </form>
    </section>
  );
}
