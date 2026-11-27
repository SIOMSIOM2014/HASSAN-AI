# HASSAN AI — Privacy and data-handling requirements

**Status: engineering requirements, not a final legal privacy policy.** The actual privacy notice shown to users must be checked against the shipped application code, backend, analytics, crash reporting, and hosting configuration.

## Core commitments

1. **Permission transparency:** explain the purpose of each Android permission before the system prompt. Do not request notification access, contacts, microphone, camera, location, or files unless a shipped feature needs it.
2. **User control:** provide a clear way to disable optional features, revoke permissions, sign out, and request deletion of account data.
3. **Data minimization:** do not collect passwords from other services, one-time verification codes, or unrelated notification content. Do not store notification text by default.
4. **Secure authentication:** use a trusted authentication provider or a properly secured backend. Never embed service-role keys, private API keys, or signing secrets in the APK or public repository.
5. **Secure transport and storage:** use HTTPS, restrict backend access per user, encrypt sensitive server-side data, and define retention periods.
6. **Third-party integrations:** connect services only through their official authorization flows and APIs. Users must understand exactly which data is shared and be able to disconnect the integration.
7. **Children and teens:** determine the intended age range and comply with applicable child-safety, consent, and platform rules before enabling public accounts or data collection.
8. **Incident response:** publish a security contact and a process for reporting, investigating, and communicating data incidents.

## Before launch

- Inventory every data type collected by the app and backend.
- Document the purpose, legal basis where applicable, retention period, and deletion path for each data type.
- Review Android permissions and third-party SDKs.
- Test account isolation so one user can never access another user's data.
- Verify that logs and crash reports do not contain private messages, tokens, passwords, or verification codes.
- Publish a complete, accurate privacy notice and terms of use.
- Complete applicable Google Play policies and regional legal review.

This document does not claim that the current prototype already implements these controls.
