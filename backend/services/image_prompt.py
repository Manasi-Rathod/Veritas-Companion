from moderation.safety import moderate_prompt
from urllib.parse import quote
import urllib.request
import urllib.error
import os


def is_image_request(prompt: str) -> bool:
  lower = prompt.lower()
  # explicit image words
  explicit = ["image", "illustration", "poster", "painting", "depict", "visual", "generate"]
  if any(word in lower for word in explicit):
    return True

  # common scene keywords (short prompts mentioning these are likely image requests)
  scene_terms = [
    "jesus",
    "mary",
    "sea of galilee",
    "good shepherd",
    "shepherd",
    "nativity",
    "crucifixion",
    "resurrection",
    "bible scene",
    "biblical scene",
    "apostle",
    "disciple",
    "last supper",
    "teaching",
  ]
  if len(prompt.strip()) <= 80 and any(term in lower for term in scene_terms):
    return True

  # short, non-question fragments are often requests for images (e.g., "Jesus as the Good Shepherd")
  words = prompt.strip().split()
  if len(words) <= 6 and len(prompt.strip()) <= 80:
    q_starts = ("what ", "how ", "is ", "are ", "do ", "does ", "can ", "should ", "why ")
    if not any(lower.startswith(s) for s in q_starts) and "?" not in prompt:
      return True

  return False


def generate_image_prompt(prompt: str) -> dict:
  safety = moderate_prompt(prompt)
  if not safety.allowed:
    return {
      "status": "Rejected",
      "label": "Moderated",
      "prompt": "",
      "reason": safety.message,
    }

  cleaned = prompt.strip().rstrip(".")
  generated_prompt = f"A respectful Christian illustration of {cleaned}, warm natural light, simple historical clothing, devotional tone."
  # Use Pollinations image endpoint when enabled; fall back to SVG preview otherwise.
  use_pollinations = os.getenv("USE_POLLINATIONS", "true").lower() in ("1", "true", "yes")
  if use_pollinations:
    candidate = pollinations_image_url(cleaned)
    # Probe the external URL; if it fails, fall back to the SVG preview so frontend shows something.
    try:
      req = urllib.request.Request(candidate, method="HEAD")
      with urllib.request.urlopen(req, timeout=5) as resp:
        if resp.status == 200:
          image_url = candidate
        else:
          image_url = build_preview_image_url(cleaned)
    except (urllib.error.HTTPError, urllib.error.URLError, ValueError):
      image_url = build_preview_image_url(cleaned)
  else:
    image_url = build_preview_image_url(cleaned)

  return {
    "status": "Safe",
    "label": "Safe",
    "prompt": generated_prompt,
    "image_url": image_url,
    "reason": "Approved after safety review.",
  }


def pollinations_image_url(prompt: str) -> str:
  # Pollinations supports a URL-based prompt interface returning an image for the prompt.
  # This avoids needing an API key for basic usage. We URL-encode the prompt.
  return f"https://image.pollinations.ai/prompt/{quote(prompt)}"


def build_preview_image_url(prompt: str) -> str:
    title = "Jesus teaching beside the Sea of Galilee"
    if "sea of galilee" not in prompt.lower():
        title = "Respectful Christian scene preview"

    svg = f"""
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 768 512" role="img" aria-label="{title}">
  <defs>
    <linearGradient id="sky" x1="0" x2="0" y1="0" y2="1">
      <stop offset="0%" stop-color="#dff7ff"/>
      <stop offset="62%" stop-color="#fff4cf"/>
      <stop offset="100%" stop-color="#f8d08a"/>
    </linearGradient>
    <linearGradient id="water" x1="0" x2="1" y1="0" y2="1">
      <stop offset="0%" stop-color="#6eb7bd"/>
      <stop offset="100%" stop-color="#2f7f91"/>
    </linearGradient>
    <filter id="soft" x="-10%" y="-10%" width="120%" height="120%">
      <feGaussianBlur stdDeviation="1.2"/>
    </filter>
  </defs>
  <rect width="768" height="512" fill="url(#sky)"/>
  <circle cx="628" cy="88" r="44" fill="#ffd66b" opacity=".92"/>
  <path d="M0 248 C126 190 214 214 318 174 C446 126 558 152 768 88 L768 512 L0 512 Z" fill="#b7c887"/>
  <path d="M0 286 C150 238 286 264 418 214 C536 170 644 184 768 142 L768 512 L0 512 Z" fill="#8daf77"/>
  <rect y="314" width="768" height="198" fill="url(#water)"/>
  <path d="M24 352 C138 332 248 374 362 350 C482 324 604 340 744 318" fill="none" stroke="#d9ffff" stroke-width="5" opacity=".65"/>
  <path d="M0 396 C108 372 230 420 358 390 C492 360 614 390 768 362" fill="none" stroke="#e8ffff" stroke-width="3" opacity=".48"/>
  <ellipse cx="374" cy="442" rx="284" ry="34" fill="#1f5d68" opacity=".15" filter="url(#soft)"/>
  <g transform="translate(358 188)">
    <ellipse cx="0" cy="206" rx="92" ry="16" fill="#59432c" opacity=".22"/>
    <path d="M-42 86 C-74 134 -64 178 -36 222 L36 222 C64 174 72 132 42 86 C24 70 -20 70 -42 86 Z" fill="#f3efe1"/>
    <path d="M-42 100 C-92 122 -122 156 -144 196" fill="none" stroke="#f3efe1" stroke-width="18" stroke-linecap="round"/>
    <path d="M42 100 C92 122 122 156 144 196" fill="none" stroke="#f3efe1" stroke-width="18" stroke-linecap="round"/>
    <circle cx="0" cy="42" r="38" fill="#b9835a"/>
    <path d="M-36 42 C-26 -10 28 -14 40 34 C34 12 18 2 -4 4 C-30 6 -40 20 -36 42 Z" fill="#5f3d2d"/>
    <path d="M-30 62 C-10 86 20 86 34 62 C24 98 -20 100 -30 62 Z" fill="#5f3d2d" opacity=".82"/>
    <path d="M-24 222 L-44 292 M24 222 L44 292" stroke="#6f5135" stroke-width="18" stroke-linecap="round"/>
  </g>
  <g fill="#6a4f35">
    <g transform="translate(188 304)">
      <circle cx="0" cy="0" r="20" fill="#9f6e4b"/>
      <path d="M-26 26 C-42 62 -38 92 -20 118 L20 118 C38 92 42 62 26 26 Z" fill="#d5b06b"/>
    </g>
    <g transform="translate(254 326)">
      <circle cx="0" cy="0" r="17" fill="#8e6042"/>
      <path d="M-22 22 C-36 52 -32 80 -16 104 L16 104 C32 80 36 52 22 22 Z" fill="#8eb1a0"/>
    </g>
    <g transform="translate(528 318)">
      <circle cx="0" cy="0" r="18" fill="#a8734f"/>
      <path d="M-24 24 C-40 56 -34 84 -18 108 L18 108 C34 84 40 56 24 24 Z" fill="#c98e73"/>
    </g>
    <g transform="translate(590 340)">
      <circle cx="0" cy="0" r="15" fill="#8f6449"/>
      <path d="M-20 20 C-32 48 -30 72 -14 94 L14 94 C30 72 32 48 20 20 Z" fill="#c7c1a3"/>
    </g>
  </g>
  <path d="M106 300 C176 270 228 278 300 300" fill="none" stroke="#55795a" stroke-width="10" stroke-linecap="round" opacity=".45"/>
  <text x="384" y="476" text-anchor="middle" fill="#f8fffb" font-family="Georgia, serif" font-size="25" font-weight="700">
    Respectful Christian scene preview
  </text>
</svg>
"""
    # Return a base64-encoded SVG data URL which is broadly supported by browsers.
    import base64
    b64 = base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return f"data:image/svg+xml;base64,{b64}"
