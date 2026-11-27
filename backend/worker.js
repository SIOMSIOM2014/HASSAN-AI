const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status,
  headers: { "content-type": "application/json; charset=utf-8", ...corsHeaders() }
});

function corsHeaders() {
  return {
    "access-control-allow-origin": "*",
    "access-control-allow-methods": "POST, GET, OPTIONS",
    "access-control-allow-headers": "content-type",
    "cache-control": "no-store"
  };
}

const recent = new Map();
function allowed(ip) {
  const now = Date.now();
  const slot = recent.get(ip);
  if (!slot || now - slot.start > 60_000) {
    recent.set(ip, { start: now, count: 1 });
    return true;
  }
  slot.count += 1;
  return slot.count <= 12;
}

async function providerRequest(path, key, payload) {
  const response = await fetch("https://api.openai.com/v1" + path, {
    method: "POST",
    headers: {
      "authorization": "Bearer " + key,
      "content-type": "application/json"
    },
    body: JSON.stringify(payload)
  });
  const raw = await response.text();
  let data;
  try { data = JSON.parse(raw); } catch { data = {}; }
  if (!response.ok) {
    const message = data?.error?.message || ("Provider returned HTTP " + response.status);
    throw new Error(message);
  }
  return data;
}

async function moderate(input, key) {
  const result = await providerRequest("/moderations", key, {
    model: "omni-moderation-latest",
    input
  });
  return Boolean(result?.results?.[0]?.flagged);
}

function outputText(result) {
  for (const item of (result.output || [])) {
    if (item.type !== "message") continue;
    for (const part of (item.content || [])) {
      if (part.type === "output_text" && part.text) return part.text;
    }
  }
  return "";
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: corsHeaders() });
    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/health") {
      return json({ ok: true, service: "HASSAN AI backend", configured: Boolean(env.OPENAI_API_KEY) });
    }
    if (request.method !== "POST" || !["/chat", "/images"].includes(url.pathname)) {
      return json({ error: "Not found" }, 404);
    }
    if (!env.OPENAI_API_KEY) return json({ error: "AI provider is not configured on the server." }, 503);

    const ip = request.headers.get("cf-connecting-ip") || "unknown";
    if (!allowed(ip)) return json({ error: "تم تجاوز حد الطلبات المؤقت. حاول لاحقاً." }, 429);

    let body;
    try {
      const raw = await request.text();
      if (raw.length > 30_000) return json({ error: "الطلب كبير جداً." }, 413);
      body = JSON.parse(raw);
    } catch {
      return json({ error: "Invalid JSON request." }, 400);
    }

    try {
      if (url.pathname === "/chat") {
        const message = typeof body.message === "string" ? body.message.trim() : "";
        if (!message || message.length > 5000) return json({ error: "اكتب رسالة من 1 إلى 5000 حرف." }, 400);
        if (await moderate(message, env.OPENAI_API_KEY)) {
          return json({ error: "لا أستطيع المساعدة في هذا الطلب. جرّب صياغة آمنة ومناسبة." }, 400);
        }
        const history = Array.isArray(body.history) ? body.history.slice(-12) : [];
        const input = history.map(item => ({
          role: item?.role === "assistant" ? "assistant" : "user",
          content: String(item?.content || "").slice(0, 5000)
        }));
        if (!input.length || input[input.length - 1].role !== "user" ||
            input[input.length - 1].content !== message) {
          input.push({ role: "user", content: message });
        }
        const result = await providerRequest("/responses", env.OPENAI_API_KEY, {
          model: env.TEXT_MODEL || "gpt-6.2-astra",
          instructions: "You are HASSAN AI, a helpful multilingual assistant. Reply in the user's language. Be clear, truthful, age-appropriate and safe for teenagers. Do not provide dangerous instructions or explicit sexual content. Never claim to have performed actions you did not perform.",
          input,
          max_output_tokens: 1200
        });
        const reply = outputText(result);
        if (!reply) return json({ error: "لم يصل رد نصي من مزود الذكاء الاصطناعي." }, 502);
        return json({ reply });
      }

      const prompt = typeof body.prompt === "string" ? body.prompt.trim() : "";
      if (!prompt || prompt.length > 4000) return json({ error: "اكتب وصف صورة من 1 إلى 4000 حرف." }, 400);
      if (await moderate(prompt, env.OPENAI_API_KEY)) {
        return json({ error: "لا يمكن إنشاء صورة من هذا الوصف. جرّب وصفاً آمناً ومناسباً." }, 400);
      }
      const result = await providerRequest("/images/generations", env.OPENAI_API_KEY, {
        model: env.IMAGE_MODEL || "gpt-image-2.5-flare",
        prompt,
        n: 1,
        size: "1024x1024",
        moderation: "auto"
      });
      const imageBase64 = result?.data?.[0]?.b64_json;
      if (!imageBase64) return json({ error: "لم يرجع مزود الصور صورة قابلة للعرض." }, 502);
      return json({ image_base64: imageBase64, mime_type: "image/png" });
    } catch (error) {
      return json({ error: String(error?.message || "حدث خطأ في خادم الذكاء الاصطناعي.").slice(0, 300) }, 502);
    }
  }
};
