# HASSAN AI backend

This folder contains the Cloudflare Worker backend used by the Android app.

## Endpoints

- `GET /health` — reports whether an AI provider is configured.
- `POST /chat` — accepts `{"message":"...","history":[{"role":"user","content":"..."}]}` and returns `{"reply":"..."}`.
- `POST /images` — accepts `{"prompt":"..."}` and returns a base64 image in `image_base64`.

## AI providers

The default configuration uses the Cloudflare Workers AI binding declared in `wrangler.toml`:

- Text: `@cf/google/gemma-4-26b-a4b-it`
- Image generation: `@cf/black-forest-labs/flux-1-schnell`
- Safety classification: `@cf/meta/llama-guard-3-8b`

An optional OpenAI provider can be used by adding `OPENAI_API_KEY` as a Cloudflare Worker Secret. Optional plain-text variables are `OPENAI_TEXT_MODEL` and `OPENAI_IMAGE_MODEL`. Never commit provider keys or paste them into chat or the Android app.

## Deploy

A parent/guardian or adult account owner should complete Cloudflare account authorization and billing review.

1. In Cloudflare, create or select the Worker named `hassan-ai-backend`.
2. Deploy this folder using Wrangler (`npx wrangler deploy` from this folder) or connect the repository through Cloudflare Workers Builds.
3. Ensure the Workers AI binding named `AI` is enabled for the Worker.
4. Open `https://YOUR-WORKER.workers.dev/health`. Expected response includes `"ok":true`, `"configured":true`, and `"provider":"cloudflare-workers-ai"`.
5. In HASSAN AI, enter the Worker base URL (without `/chat` or `/images`) in the HTTPS server field and save it.

Workers AI usage may incur charges or be subject to account limits. Review the current Cloudflare pricing and set usage limits before public sharing. The in-memory per-IP limiter is best-effort only; configure Cloudflare rate limiting/WAF for production.

## Local validation

Run `node --check worker.js` with a current Node.js runtime. This checks syntax only; live model calls require deployment to an authorized Cloudflare account.
