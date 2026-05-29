import { useState, useEffect } from "react";
import { ChevronDown, Image, ShieldAlert } from "lucide-react";
import { Badge } from "./Badge";

export function MessageBubble({ message }) {
  const isUser = message.role === "user";
  const tone = message.moderationTriggered ? "red" : "green";
  const visibleBadges = message.badges?.filter((badge) => badge !== "Safety Checked") || [];
  
  // local state for image loading handled inside ImageContainer

  return (
    <article className={`flex ${isUser ? "justify-end" : "justify-start"}`}>
      <div
        className={`max-w-3xl rounded-3xl px-5 py-4 shadow-sm ${
          isUser
            ? "rounded-br-md bg-veritas-green text-white"
            : "rounded-bl-md border border-slate-200 bg-white text-slate-800"
        }`}
      >
        <div className="mb-2 text-xs font-black uppercase tracking-wide opacity-70">
          {isUser ? "You" : "Veritas"}
        </div>
        <div className="whitespace-pre-wrap text-[15px] leading-7">{message.content}</div>

        {!isUser && visibleBadges.length ? (
          <div className="mt-4 flex flex-wrap gap-2">
            {visibleBadges.map((badge) => (
              <Badge key={badge} tone={badge.includes("Triggered") || badge.includes("Attention") ? "red" : tone}>
                {badge}
              </Badge>
            ))}
          </div>
        ) : null}

        {!isUser && message.imagePrompt ? (
          <div className="mt-4 rounded-2xl border border-emerald-100 bg-emerald-50 p-3">
            <div className="mb-2 flex items-center gap-2 text-sm font-bold text-emerald-800">
              <Image size={16} /> Generated Image
            </div>
            {message.imagePrompt.image_url ? (
              <ImageContainer imageUrl={message.imagePrompt.image_url} />
            ) : null}
            <p className="text-sm leading-6 text-emerald-900">{message.imagePrompt.prompt || message.imagePrompt.reason}</p>
          </div>
        ) : null}

        {!isUser && message.citations?.length ? (
          <div className="mt-4 border-t border-slate-100 pt-3">
            <p className="text-xs font-bold uppercase tracking-wide text-slate-400">Grounded Sources</p>
            <ul className="mt-2 space-y-1 text-sm text-slate-600">
              {message.citations.map((citation) => (
                <li key={citation}>{citation}</li>
              ))}
            </ul>
          </div>
        ) : null}

        {!isUser && message.retrievedContext?.length ? (
          <details className="mt-3 rounded-2xl bg-slate-50 p-3 text-sm text-slate-600">
            <summary className="flex cursor-pointer items-center justify-between font-bold text-slate-700">
              Retrieved Context <ChevronDown size={16} />
            </summary>
            <div className="mt-3 space-y-3">
              {message.retrievedContext.map((chunk) => (
                <div key={chunk.id} className="rounded-xl border border-slate-200 bg-white p-3">
                  <p className="font-bold text-slate-800">{chunk.title}</p>
                  <p className="mt-1 line-clamp-4 text-xs leading-5">{chunk.text}</p>
                </div>
              ))}
            </div>
          </details>
        ) : null}

        {!isUser && message.moderationTriggered ? (
          <div className="mt-3 flex items-center gap-2 text-sm font-semibold text-red-700">
            <ShieldAlert size={16} /> Moderation triggered
          </div>
        ) : null}
      </div>
    </article>
  );
}

function ImageContainer({ imageUrl }) {
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(false);

  useEffect(() => {
    setLoading(true);
    setError(false);
  }, [imageUrl]);

  return (
    <div className="mb-3 w-full">
      <div className="relative">
        {loading && !error ? (
          <div className="animate-pulse mb-3 aspect-[3/2] w-full rounded-xl border border-emerald-100 bg-emerald-100" />
        ) : null}

        {error ? (
          <div className="mb-3 aspect-[3/2] w-full rounded-xl border border-emerald-100 bg-emerald-50 flex items-center justify-center text-sm text-emerald-800">
            Image unavailable
          </div>
        ) : (
          <img
            src={imageUrl}
            alt="Generated Christian scene preview"
            className={`mb-3 aspect-[3/2] w-full rounded-xl border border-emerald-100 object-cover ${loading ? "hidden" : ""}`}
            loading="lazy"
            onLoad={() => setLoading(false)}
            onError={() => {
              setLoading(false);
              setError(true);
            }}
          />
        )}
      </div>
    </div>
  );
}
