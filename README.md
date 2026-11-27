# HASSAN AI

Arabic Android assistant prototype (source version 1.2).

## Project source
The original Android project is stored as the Base64 text file `HASSAN-AI-source.tar.gz.b64`. The GitHub Actions workflow decodes and extracts it before building.

## Build an APK
1. Open the **Actions** tab.
2. Select **Build HASSAN AI APK**.
3. Choose **Run workflow** if no run started automatically.
4. After the run succeeds, open it and download the artifact named `HASSAN-AI-debug-apk`.

## Important limitations
This is a prototype, not a fully connected cloud AI assistant. It can read supported notification previews only after the device owner explicitly grants Android Notification Access. It does not have unrestricted access to private chats and does not send replies automatically. Sensitive codes and password-like notifications are skipped. Platform integrations require separate official permissions and APIs.

The APK must be built and tested on a real device before it can be described as ready for general use.