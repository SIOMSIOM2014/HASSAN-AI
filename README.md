# HASSAN AI Pro

**HASSAN AI Pro** is an Android assistant project currently in prototype stage. The project is being prepared for broader public use with an emphasis on clear permissions, user privacy, accessibility, and reliable builds.

## Current build

- Android debug APK is built by GitHub Actions.
- A custom HASSAN AI launcher icon is installed during the build.
- The latest recorded build completed successfully (27 November 2026).
- This confirms compilation and artifact creation only; it is **not** a substitute for testing on real Android phones and tablets.

## Project source

The Android source archive is stored as Base64 text in `HASSAN-AI-source.tar.gz.b64`. The workflow restores it before building.

## Build an APK

1. Open the **Actions** tab.
2. Select **Build HASSAN AI APK**.
3. Choose **Run workflow** if a new build is needed.
4. When the run succeeds, open it and download `HASSAN-AI-debug-apk`.

## What the current prototype can and cannot do

- It can read supported notification previews only after the device owner explicitly grants Android Notification Access.
- It does not have unrestricted access to private chats, accounts, or other apps.
- It does not send replies automatically.
- Sensitive codes and password-like notifications are skipped.
- Messenger, Telegram, Facebook, email, and other services need their own supported official APIs, OAuth consent, and provider approval where required. Installing HASSAN AI alone cannot grant access to those accounts.
- The upgrade branch adds backend capability/model discovery endpoints and automated smoke tests. It does not by itself implement voice, image generation, live web search, document processing, social publishing, cloud memory, or multi-user accounts.
- A cloud AI conversation service, individual user accounts, synchronized chat history, and public multi-user infrastructure are **not confirmed as implemented** in this prototype.

## Upgrade branch

See [HASSAN AI upgrade roadmap](docs/HASSAN_AI_UPGRADE_ROADMAP.md). The backend exposes `GET /capabilities` and `GET /models`; these endpoints report which integrations are available and which still require implementation. Run `node scripts/test-backend.mjs` for backend smoke tests.

## Public-release principles

Before public distribution, the project should complete the checks in [the public release checklist](docs/PUBLIC_RELEASE_CHECKLIST.md) and publish a truthful privacy notice based on the actual code and hosting configuration.

The app should:
- request each Android permission only when its feature is used and explain why;
- let users revoke permissions and delete their data;
- avoid collecting passwords, verification codes, or message contents unless a clearly described feature truly requires them;
- use official provider integrations and secure server-side handling for any private API credentials;
- provide a support/contact route, version information, and a way to report security issues;
- be tested on a range of Android versions, screen sizes, and network conditions.

**Do not describe this prototype as a fully connected AI assistant or as production-ready until these capabilities are implemented, independently reviewed, and tested on real devices.**
