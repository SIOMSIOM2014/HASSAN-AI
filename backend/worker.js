const FREE_CHAT_MODELS = new Set([
  "@cf/zai-org/glm-4.7-flash",
  "@cf/google/gemma-4-26b-a4b-it",
  "@cf/nvidia/nemotron-3-120b-a12b"
]);
const DEFAULT_MODEL = "@cf/zai-org/glm-4.7-flash";

function corsHeaders() {
  return {
    "access-control-allow-origin": "*",
    "access-control-allow-methods": "POST, GET, OPTIONS",
    "access-control-allow-headers": "content-type",
    "cache-control": "no-store"
  };
}
const json = (data, status = 200) => new Response(JSON.stringify(data), {
  status, headers: { "content-type": "application/json; charset=utf-8", ...corsHeaders() }
});

const recent = new Map();
function allowed(ip) {
  const now = Date.now(), slot = recent.get(ip);
  if (!slot || now - slot.start > 60_000) {
    recent.set(ip, { start: now, count: 1 });
    return true;
  }
  slot.count += 1;
  return slot.count <= 12;
}

async function moderate(input, env) {
  if (!env.AI) throw new Error("Workers AI binding is not configured.");
  const result = await env.AI.run("@cf/meta/llama-guard-3-8b", {
    messages: [{ role: "user", content: String(input).slice(0, 4000) }],
    max_tokens: 120
  });
  const verdict = String(result?.response || "").trim().toLowerCase();
  if (!verdict) throw new Error("Safety check did not return a result.");
  return verdict.startsWith("unsafe") || verdict.includes("\\nunsafe");
}

function capabilityReport(env) {
  return {
    product: "HASSAN AI",
    version: "upgrade-preview",
    providerConfigured: Boolean(env.AI),
    features: [
      { id: "assistant-chat", name: "AI conversation", status: env.AI ? "available" : "needs-provider", endpoint: "/chat" },
      { id: "translation", name: "Text translation", status: env.AI ? "available" : "needs-provider", endpoint: "/translate" },
      { id: "model-selection", name: "Approved free model selection", status: env.AI ? "available" : "needs-provider", endpoint: "/models" },
      { id: "image-generation", name: "Image generation", status: "unavailable", reason: "Provider access and account quota have not yet been verified." },
      { id: "voice", name: "Voice conversation", status: "android-client-integration-required" },
      { id: "web-search", name: "Live web search with citations", status: "integration-required" },
      { id: "file-tools", name: "PDF, Word and spreadsheet tools", status: "integration-required" },
      { id: "video-studio", name: "Storyboard and video export", status: "integration-required" },
      { id: "social-publishing", name: "Social account management", status: "official-oauth-and-provider-approval-required" },
      { id: "cloud-memory", name: "Cross-device synchronized memory", status: "secure-account-storage-required" },
      { id: "learning", name: "Structured coding and AI learning", status: "curriculum-module-required" },
      { id: "admin-console", name: "Administration and analytics dashboard", status: "web-console-required" }
    ],
    models: [...FREE_CHAT_MODELS],
    paidFallback: false
  };
}

export default {
  async fetch(request, env) {
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: corsHeaders() });
    const url = new URL(request.url);
    const path = url.pathname.startsWith("/api/") ? url.pathname.slice(4) : url.pathname;

    if (request.method === "GET" && (path === "/health" || path === "/")) {
      return json({
        ok: true,
        service: "HASSAN AI",
        configured: Boolean(env.AI),
        provider: env.AI ? "cloudflare-workers-ai-free-only" : "not-configured",
        paidFallback: false,
        freeChatModels: [...FREE_CHAT_MODELS],
        imageGeneration: "disabled-until-free-access-is-verified"
      });
    }
    if (request.method === "GET" && path === "/capabilities") {
      return json(capabilityReport(env));
    }
    if (request.method === "GET" && path === "/models") {
      return json({
        default: env.TEXT_MODEL && FREE_CHAT_MODELS.has(env.TEXT_MODEL) ? env.TEXT_MODEL : DEFAULT_MODEL,
        models: [...FREE_CHAT_MODELS].map(id => ({ id, access: "configured-free-model-candidate" })),
        paidFallback: false
      });
    }
    if (request.method !== "POST" || !["/chat", "/images", "/translate"].includes(path)) {
      return json({ error: "المسار غير موجود." }, 404);
    }
    if (!env.AI) return json({ error: "خدمة Workers AI غير مهيأة على الخادم." }, 503);

    const ip = request.headers.get("cf-connecting-ip") || "unknown";
    if (!allowed(ip)) return json({ error: "تم تجاوز حد الطلبات المؤقت. حاول لاحقاً." }, 429);

    let body;
    try {
      const raw = await request.text();
      if (raw.length > 30_000) return json({ error: "الطلب كبير جداً." }, 413);
      body = JSON.parse(raw);
    } catch { return json({ error: "بيانات الطلب غير صالحة." }, 400); }

    try {
      if (path === "/images") {
        return json({
          error: "إنشاء الصور متوقف مؤقتاً في النسخة الحالية حتى يتم التحقق من توفر النموذج وحصة الحساب. لم يتم استخدام أي نموذج مدفوع."
        }, 503);
      }

      let message = typeof body.message === "string" ? body.message.trim() : "";
      if (path === "/translate") {
        const source = typeof body.text === "string" ? body.text.trim() : "";
        const target = typeof body.targetLanguage === "string" ? body.targetLanguage.trim() : "";
        if (!source || source.length > 5000 || !target || target.length > 80) {
          return json({ error: "أدخل النص واللغة المطلوبة للترجمة." }, 400);
        }
        message = "ترجم النص التالي إلى " + target + ". أعد الترجمة فقط دون شرح إضافي:\\n\\n" + source;
      }
      if (!message || message.length > 5000) return json({ error: "اكتب رسالة من 1 إلى 5000 حرف." }, 400);
      if (await moderate(message, env)) {
        return json({ error: "لا أستطيع المساعدة في هذا الطلب. جرّب صياغة آمنة ومناسبة." }, 400);
      }

      const requested = typeof body.model === "string" ? body.model : "auto";
      const model = requested === "auto" || !requested ? (env.TEXT_MODEL && FREE_CHAT_MODELS.has(env.TEXT_MODEL) ? env.TEXT_MODEL : DEFAULT_MODEL) : requested;
      if (!FREE_CHAT_MODELS.has(model)) {
        return json({ error: "هذا النموذج غير موجود في قائمة النماذج المجانية المعتمدة." }, 400);
      }

      const history = Array.isArray(body.history) ? body.history.slice(-12) : [];
      const safeHistory = history.map(item => ({
        role: item?.role === "assistant" ? "assistant" : "user",
        content: String(item?.content || "").slice(0, 5000)
      })).filter(item => item.content);
      if (!safeHistory.length || safeHistory[safeHistory.length - 1].role !== "user" ||
          safeHistory[safeHistory.length - 1].content !== message) {
        safeHistory.push({ role: "user", content: message });
      }
      const instructions = "You are HASSAN AI, a reliable multilingual assistant. Always answer in the language of the latest user message; for Arabic, use clear natural Arabic. Read the full supplied conversation history before replying and follow the latest instruction. Identify exactly what the user asks, answer that request first, and do not replace it with a loosely related answer. For factual questions, separate confirmed facts from estimates; do not invent names, dates, prices, links, quotations, sources, or actions. If the answer depends on current information that is not provided, explicitly say that live web access is not enabled instead of guessing. For technical tasks, give concrete steps and point out missing permissions or configuration. Check arithmetic and internal consistency before responding. If a request is ambiguous, ask one short clarifying question. Be concise but sufficiently complete, respectful, and age-appropriate. Never claim to have browsed, tested a device, changed a cloud account, deployed a service, or completed an action unless the tool result confirms it.";
      const result = await env.AI.run(model, {
        messages: [{ role: "system", content: instructions }, ...safeHistory],
        max_tokens: 1800,
        temperature: 0.25,
        top_p: 0.85
      });
      const reply = String(result?.response || "").trim();
      if (!reply) return json({ error: "لم يصل رد نصي من النموذج المجاني." }, 502);
      if (await moderate(reply, env)) return json({ error: "تعذر عرض الرد لأنه لم يجتز فحص السلامة." }, 502);
      return json({ reply, response: reply, model, provider: "cloudflare-workers-ai-free-only" });
    } catch (error) {
      const message = String(error?.message || "حدث خطأ في خادم الذكاء الاصطناعي.").slice(0, 300);
      return json({ error: message }, 502);
    }
  }
};
