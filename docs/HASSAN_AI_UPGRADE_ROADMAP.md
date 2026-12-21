# HASSAN AI — Upgrade roadmap and capability contract

This document separates implemented capabilities from planned integrations. A feature must not be presented as working until its provider, permissions, tests, and Android UI are in place.

## Implemented in this upgrade branch
- Cloudflare Workers AI chat using an explicit free-model allow-list.
- Conversation context passed by the client (bounded to the latest 12 messages).
- Text translation through the chat model.
- Capability discovery at `GET /capabilities`.
- Model discovery at `GET /models`.
- Clear unavailable status for image generation rather than pretending it works.
- Basic backend smoke tests for the above endpoints and model restrictions.

## Product features to build in stages
1. **Core assistant:** Arabic-first multilingual chat, streaming responses, conversation search, local chat history, export and delete controls.
2. **Voice:** speech-to-text and text-to-speech with explicit microphone permission, visible recording state, and user-controlled playback.
3. **Vision and images:** image understanding and image creation only after a supported model is verified; show quota and provider errors honestly.
4. **Research:** web search with source links, dates, and citations; distinguish sourced facts from model-generated suggestions.
5. **Documents:** import and summarize PDF, DOCX, TXT, CSV and XLSX; require explicit file selection and provide downloadable outputs.
6. **Creation studio:** writing, social captions, thumbnails, storyboards and video workflows. Video export requires a supported rendering service and must not be represented as built until tested.
7. **Learning tools:** guided coding, language practice, quizzes, and the existing Parking Academy and Sky Explorer experiences.
8. **Integrations:** official OAuth/API connections for social networks, messaging, email, calendars and cloud storage. Never scrape private accounts or bypass provider permissions; never send or publish without clear user authorization.
9. **Personal workspace:** optional encrypted account-backed sync, user-visible memory controls, data export and deletion. Keep local-only mode available.
10. **Administration:** secure admin console, rate limits, usage metrics, abuse monitoring, audit logs, and support/reporting paths.

## Architecture and security requirements
- Keep provider secrets in server-side secret storage, never in the APK or source repository.
- Replace wildcard CORS with an explicit production allow-list before public release.
- Use durable per-user rate limiting and authentication before multi-user public rollout; the in-memory limiter is only a best-effort development safeguard.
- Do not store raw private conversations by default. If sync is added, document retention, encryption, deletion and access controls.
- Request Android permissions only at point of use and explain their purpose.
- Review WebView file access settings and remove unsafe universal file URL access.
- Keep existing Studio activities and user content unless a tested replacement is demonstrably better.

## Validation and release gates
- Run backend smoke tests and `node --check backend/worker.js`.
- Build the Android APK in GitHub Actions and inspect the artifact.
- Test on real devices across supported Android versions, screen sizes and weak networks.
- Verify every integration with real provider credentials and user consent.
- Publish a privacy notice matching actual behavior; do not call the app production-ready until the release checklist is satisfied.
