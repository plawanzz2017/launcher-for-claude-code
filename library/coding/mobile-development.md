---
name: mobile-development
group: programming-software-engineering
description: "Build or change an iOS, Android or cross-platform (Flutter, React Native) app: lifecycle, permissions, offline data and store release. Pick it for phone and tablet app work."
keywords_th: ["พัฒนาแอปมือถือ", "แอป Android", "แอป iOS", "Flutter React Native", "ขออนุญาตกล้องตำแหน่ง", "ส่งแอปขึ้น Store", "แอปใช้งานออฟไลน์"]
keywords_en: ["mobile app", "Android iOS", "Flutter", "React Native", "runtime permissions", "push notifications", "app store submission", "offline sync"]
related: ["react-development", "typescript-developer", "ui-testing", "api-integration"]
defers_to: ["engineering-core", "testplan"]
---
# mobile-development

## When to use
- Adding a screen or feature to a Flutter, React Native, Swift or Kotlin app, such as a camera upload with offline queueing.
- Handling runtime permissions, push notifications or background work that behaves differently across OS versions.
- Preparing a build for Google Play or the App Store, including signing, versioning and review requirements.

## When NOT to use
- Desktop programs: use `desktop-application`.
- Server endpoints the app calls: use `backend-development`.

## Procedure
1. Identify the framework, minimum OS versions, build flavors and release tracks from project files; confirm anything unclear with the user.
2. Model the app lifecycle: process death and restore, backgrounding, rotation, low memory. Persist state that must survive and keep it out of view objects.
3. Request permissions in context, explain the reason, and implement every outcome: granted, denied, denied permanently, and revoked later in settings.
4. Design networking for unreliable links: timeouts, retry with backoff, idempotent writes, a local cache or queue, and conflict handling when the device reconnects.
5. Protect data: keep tokens in the platform secure store (Keychain or Keystore), use TLS, avoid logging personal data, and do not ship secrets inside the binary.
6. Check UI across small and large screens, font scaling, dark mode, safe areas and accessibility labels.
7. Test: unit tests for logic, widget or component tests, and device tests on at least one low-end Android and one current iOS device or simulator.
8. Release: bump version and build number, sign with the team's managed keys, complete store privacy declarations, and plan staged rollout.

## Output
Code changes with a test list, a permission and data-use summary for store forms, and release notes including version, build number and rollout plan.

## Verify
- Killing the app mid-operation and relaunching restores a consistent state with no duplicate submissions.
- Each permission denial path shows usable behavior rather than a crash or blank screen.
- The release build, not only the debug build, passes the main flow with network off and on.
