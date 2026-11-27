# HASSAN AI backend

This folder contains a Cloudflare Worker backend for the Android app.

## Endpoints

- `GET /health` — reports whether the provider secret is configured.
- `POST /chat` — accepts `{"message":"...","history":[{"role":"user","content":"..."}]}` and returns `{"reply":"..."}`.
- `POST /images` — accepts `{"prompt":"..."}` and returns a base64 PNG in `image_base64`.

The Worker calls the OpenAI Responses API for text, the Images API for image generation, and the Moderations API before processing user text or image prompts. The provider key stays in the server secret store and is never embedded in the Android app.

## Deployment and account ownership

A parent/guardian or the adult who owns the AI provider and hosting accounts should perform deployment and billing setup. Do not send API keys in chat, commit them to GitHub, or paste them into the Android app.

1. Create a Cloudflare Worker using the files in this folder (Worker entry point: `worker.js`).
2. In the Worker settings, add a Secret named `OPENAI_API_KEY` with the provider key. Never use a plain text variable for this secret.
3. Deploy the Worker. Set `TEXT_MODEL` and `IMAGE_MODEL` as ordinary variables if different models are enabled for the account.
4. Open the deployed `/health` endpoint. It should return `ok: true` and `configured: true`.
5. In HASSAN AI, open the AI chat screen, paste the Worker base URL (without `/chat` or `/images`) into the HTTPS server field, and save it.

Provider API usage may incur charges and model access depends on the provider account. Configure provider spending limits and Cloudflare rate-limiting/WAF rules before sharing the app publicly. The in-memory per-IP limiter in this starter Worker is best-effort only and is not a substitute for production edge rate limiting.

## Local validation

Run a JavaScript syntax check with a current Node.js runtime:

```sh
node --check worker.js
```

This repository does not contain a provider API key and cannot verify live provider responses until the account owner configures the secret.
