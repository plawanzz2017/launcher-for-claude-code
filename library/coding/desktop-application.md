---
name: desktop-application
group: programming-software-engineering
description: "Design, build or modify a desktop app (WinForms, WPF, Electron, Qt or similar) covering UI thread, installer, settings and updates. Pick it for native or packaged desktop software."
keywords_th: ["แอปเดสก์ท็อป", "โปรแกรมบน Windows", "สร้างโปรแกรม GUI", "ตัวติดตั้งโปรแกรม", "โปรแกรมค้างหน้าจอ", "อัปเดตโปรแกรมอัตโนมัติ"]
keywords_en: ["desktop app", "WPF WinForms", "Electron app", "Qt GUI", "installer MSI MSIX", "UI thread freeze", "auto update"]
related: ["csharp-developer", "cpp-developer", "ui-design", "ui-testing"]
defers_to: ["engineering-core", "testplan"]
---
# desktop-application

## When to use
- Adding a feature to an existing WPF, WinForms, Electron or Qt application, such as a settings dialog or a background sync.
- Fixing a window that freezes because long work runs on the UI thread.
- Packaging an app for distribution: installer, code signing, per-user versus per-machine install, update channel.

## When NOT to use
- Phone or tablet apps: use `mobile-development`.
- Web pages and browser-only UIs: use `frontend-development`.

## Procedure
1. Identify the toolkit, runtime version, target OS versions and architecture (x64, ARM64) from project files; confirm anything not stated.
2. Map the structure: entry point, main window, view-model or controller layer, services, persistence. Keep UI separate from logic (MVVM or equivalent) so logic is testable without a window.
3. Keep the UI thread free: move I/O and heavy work to async tasks or workers, marshal results back through the dispatcher, support cancellation, and guard against re-entrancy from repeated clicks.
4. Store settings and data in the per-user app-data location, not the install directory; handle missing, corrupt and older-version files with defaults and a versioned format.
5. Handle OS concerns: DPI scaling on multi-monitor setups, high-contrast and keyboard navigation, single-instance behavior, crash and unhandled-exception logging without personal data.
6. Packaging: pick the installer format, sign binaries, make upgrade and uninstall leave user data intact, and define how updates are delivered and verified.
7. Test: unit-test view-models, run UI automation on key flows, and try a clean machine or VM without the dev toolchain.

## Output
Code changes plus a packaging and update description, a list of supported OS and runtime versions, and manual test notes for UI behavior.

## Verify
- The window stays responsive during the slowest operation, and cancelling it leaves state consistent.
- A clean-machine install, upgrade over the previous version and uninstall all work, and user settings survive the upgrade.
- Rendering and layout remain correct at 100%, 150% and 200% scaling.
