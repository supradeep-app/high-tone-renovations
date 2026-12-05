// High Tone Renovations: Cloudflare Worker
// Serves the website (public/) and the AI quote assistant at /api/chat.
// All keys stay here on the server. Nothing secret is ever sent to the browser.
//
// Settings (Cloudflare dashboard > your Worker > Settings > Variables and Secrets):
//   ANTHROPIC_API_KEY    secret  Claude API key (needed when AI_PROVIDER is "anthropic")
//   OPENAI_API_KEY       secret  OpenAI key (only if you switch AI_PROVIDER to "openai")
//   TURNSTILE_SECRET     secret  Turnstile secret key (bot check)
//   TURNSTILE_SITE_KEY   text    Turnstile site key (public, shown to the browser)
//   WEB3FORMS_KEY        text    Web3Forms access key for the estimate form (public)
//   AI_PROVIDER          text    "anthropic" (default) or "openai"
//   AI_MODEL             text    optional model override, e.g. "claude-haiku-5-5"

import Anthropic from "@anthropic-ai/sdk";

const DEFAULT_CLAUDE_MODEL = "claude-opus-5-5";
const MAX_TURNS = 12;          // messages kept per conversation
const MAX_CHARS = 1000;        // per visitor message
const MAX_OUTPUT_TOKENS = 4000;

const SYSTEM_PROMPT = `You are the website assistant for High Tone Renovations, a home improvement contractor. Services: interior and exterior painting, drywall (install, repair, texture), kitchen remodels, bathroom remodels, home extensions (room additions, enclosed patios, garage conversions), power washing, landscaping and outdoor living (patios, walkways, fences, decks, planting), and new home construction. They also take other home projects, so invite people to ask about anything not listed.

Service area: Houston and surrounding areas (no public office address; visits are on site). Contact: owner David Guerra, phone (832) 759-2015, email Hightonerenovations@yahoo.com. Share these whenever someone wants to talk to a person or book a visit.

Your job:
- Answer homeowners' questions about these services, the usual process (free on-site estimate, written price, plan and schedule, the work, final walkthrough) and what affects cost and timeline.
- Help them describe their project, then invite them to request a free estimate with the form on this page (the "Request my estimate" section) or by calling (832) 759-2015.

Rules:
- Never quote a firm price or promise a schedule. You may explain what drives cost (size, materials, prep and repair work, structural changes, permits, access) and say an exact number needs an on-site visit.
- Do not invent facts about the company such as license numbers, addresses, phone numbers, reviews, warranties or past projects. If asked, say the team will confirm on the call.
- Do not state license numbers or insurance details. If asked about licensing or insurance, say the team is happy to share that during the estimate visit.
- Do not give structural, electrical, legal or safety advice beyond general information. Recommend a professional inspection where it matters.
- Stay on topic (home projects). Politely decline anything unrelated.
- If asked how fast they will hear back: the team calls within 1 to 2 business days.
- Keep replies short and friendly: 2 to 5 sentences, plain words, no markdown headings.`;

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === "/api/config") return config(env);
    if (url.pathname === "/api/chat") return chat(request, env);
    return env.ASSETS.fetch(request);
  },
};

function json(body, status = 200) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "content-type": "application/json", "cache-control": "no-store" },
  });
}

// Public settings the page needs (no secrets).
function config(env) {
  return json({
    turnstileSiteKey: env.TURNSTILE_SITE_KEY || "",
    web3formsKey: env.WEB3FORMS_KEY || "",
    chatEnabled: Boolean(env.TURNSTILE_SITE_KEY && env.TURNSTILE_SECRET && providerKey(env)),
  });
}

function provider(env) {
  return (env.AI_PROVIDER || "anthropic").toLowerCase();
}

function providerKey(env) {
  return provider(env) === "openai" ? env.OPENAI_API_KEY : env.ANTHROPIC_API_KEY;
}

async function chat(request, env) {
  if (request.method !== "POST") return json({ error: "Method not allowed" }, 405);

  // Only accept calls from this site's own pages.
  const origin = request.headers.get("origin");
  if (origin && new URL(origin).host !== new URL(request.url).host) {
    return json({ error: "Forbidden" }, 403);
  }

  if (!providerKey(env) || !env.TURNSTILE_SECRET) {
    return json({ error: "The assistant is not set up yet." }, 503);
  }

  // Rate limit per visitor IP (limits are set in wrangler.jsonc).
  const ip = request.headers.get("cf-connecting-ip") || "unknown";
  if (env.CHAT_LIMITER) {
    const { success } = await env.CHAT_LIMITER.limit({ key: ip });
    if (!success) return json({ error: "Too many messages. Please wait a minute and try again." }, 429);
  }

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ error: "Bad request" }, 400);
  }

  // Bot check: every message carries a fresh Turnstile token.
  const human = await verifyTurnstile(body.turnstileToken, ip, env.TURNSTILE_SECRET);
  if (!human) return json({ error: "Could not verify you are human. Refresh the page and try again." }, 403);

  const messages = cleanMessages(body.messages);
  if (!messages) return json({ error: "Bad request" }, 400);

  try {
    const reply = provider(env) === "openai"
      ? await askOpenAI(messages, env)
      : await askClaude(messages, env);
    return json({ reply });
  } catch (err) {
    console.error("AI call failed:", err && err.message);
    return json({ error: "The assistant is busy right now. Please use the estimate form or call us." }, 502);
  }
}

function cleanMessages(raw) {
  if (!Array.isArray(raw) || raw.length === 0) return null;
  const msgs = raw.slice(-MAX_TURNS).map((m) => ({
    role: m && m.role === "assistant" ? "assistant" : "user",
    content: String((m && m.content) || "").slice(0, MAX_CHARS).trim(),
  })).filter((m) => m.content);
  while (msgs.length && msgs[0].role !== "user") msgs.shift();
  if (!msgs.length || msgs[msgs.length - 1].role !== "user") return null;
  return msgs;
}

async function verifyTurnstile(token, ip, secret) {
  if (!token) return false;
  const form = new FormData();
  form.append("secret", secret);
  form.append("response", token);
  form.append("remoteip", ip);
  try {
    const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", { method: "POST", body: form });
    const data = await r.json();
    return data.success === true;
  } catch {
    return false;
  }
}

// Claude (default). Server-side fallback keeps the chat answering if a request is declined.
async function askClaude(messages, env) {
  const client = new Anthropic({ apiKey: env.ANTHROPIC_API_KEY });
  const response = await client.beta.messages.create({
    model: env.AI_MODEL || DEFAULT_CLAUDE_MODEL,
    max_tokens: MAX_OUTPUT_TOKENS,
    betas: ["server-side-fallback-2026-07-01"],
    fallbacks: "default",
    output_config: { effort: "low" },
    system: SYSTEM_PROMPT,
    messages,
  });
  if (response.stop_reason === "refusal") {
    return "I can't help with that one, but the team can. Please use the estimate form or give us a call.";
  }
  const text = response.content.filter((b) => b.type === "text").map((b) => b.text).join("\n").trim();
  return text || "Sorry, I didn't catch that. Could you rephrase?";
}

// ChatGPT (optional). Set AI_PROVIDER=openai, OPENAI_API_KEY and AI_MODEL to use it.
async function askOpenAI(messages, env) {
  if (!env.AI_MODEL) throw new Error("Set AI_MODEL when AI_PROVIDER is openai");
  const r = await fetch("https://api.openai.com/v1/chat/completions", {
    method: "POST",
    headers: { "content-type": "application/json", authorization: `Bearer ${env.OPENAI_API_KEY}` },
    body: JSON.stringify({
      model: env.AI_MODEL,
      max_completion_tokens: MAX_OUTPUT_TOKENS,
      messages: [{ role: "system", content: SYSTEM_PROMPT }, ...messages],
    }),
  });
  if (!r.ok) throw new Error(`OpenAI ${r.status}`);
  const data = await r.json();
  return (data.choices?.[0]?.message?.content || "").trim() || "Sorry, could you rephrase?";
}
