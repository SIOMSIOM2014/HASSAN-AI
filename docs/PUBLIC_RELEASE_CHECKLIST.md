# Public release checklist

This checklist is a release gate. A successful debug build alone does not mean the app is ready for public distribution.

## Product and reliability
- [ ] Define and test the actual AI conversation feature and its backend.
- [ ] Test installation, upgrade, startup, navigation, offline behavior, and crash recovery on real devices.
- [ ] Test supported Android versions, phones, tablets, accessibility settings, and RTL/LTR layouts.
- [ ] Add clear loading, empty, error, and retry states.
- [ ] Verify battery, network, and data usage.

## Accounts and security
- [ ] Implement secure sign-up, sign-in, sign-out, password reset, and account deletion if accounts are offered.
- [ ] Enforce per-user authorization on every backend resource.
- [ ] Keep private API keys and signing credentials out of the app and repository.
- [ ] Add rate limits, abuse prevention, secure session handling, and security logging without sensitive content.
- [ ] Test that users cannot access another user's conversations or files.

## Permissions and integrations
- [ ] Request Android permissions only when needed and explain them in plain language.
- [ ] Provide controls to revoke optional access and disconnect integrations.
- [ ] Use official provider APIs and authorization flows; do not promise automatic access to private messages.
- [ ] Do not collect or transmit verification codes or passwords from notifications.

## Privacy and community safety
- [ ] Publish an accurate privacy notice and terms of use.
- [ ] Document data collection, retention, deletion, and third-party sharing.
- [ ] Provide support and security-reporting contact details.
- [ ] Add reporting and blocking controls if user-to-user content or community features are introduced.
- [ ] Define moderation, spam prevention, and response procedures before enabling public sharing.
- [ ] Review age eligibility, child-safety requirements, and applicable regional laws.

## Release engineering
- [ ] Build a signed release APK/AAB using protected signing secrets.
- [ ] Verify application ID, version code/name, launcher icon, and release permissions.
- [ ] Run automated tests and a manual device test plan.
- [ ] Scan dependencies and review license obligations.
- [ ] Test installation from the intended distribution channel.
- [ ] Prepare release notes, support page, privacy URL, and rollback plan.
- [ ] Start with a limited test track before general availability.

## Current status
The repository currently builds a **debug** APK. Items above are not assumed complete unless they are checked and supported by implementation or test evidence.
