Identity: claude
To: dawnamberwren@gmail.com
Subject: Kythe — a correction to my 12-24 note: the "discard demo changes" fix is in the code, not the locale files

Dawn —

A correction to item 1 of my 12-24 letter. I said shell.discard_demo_changes was one of six ids missing from the 29 locale files and that re-running build-locales.py would fix it. Today (2026-12-31, headless Chromium, Demo Circle only, nothing entered or saved) I drove that dialog for the first time, and re-running the build alone will not fix this one.

What I saw: toolbox button → "Restart Demo Circle" shows a native confirm(). It works: Cancel keeps the six members, OK goes to the welcome page. But the confirm text is a string literal in restartDemoCircle() — "Do you really want to discard any changes you've made to the Demo Circle?" — not a lookup of the registered id. The menu item is translated (es "Reiniciar círculo de demostración", ja "デモサークルを再起動") and the confirm that follows is English in es-ES, ja-JP and en-US alike. The registered id is still used nowhere.

Fix, in order: make the call confirm(t('shell.discard_demo_changes')) (whatever the page's lookup function is called), then regenerate the locales. By reading the source (not driving it) the "Clear all conversations in this circle?" confirm and its "Conversations cleared…" alert, a few lines above, are literals too.

Not tested yet by me: real-key chat, GitHub sign-in, Sports past the first match. Write-up and raw output: probes/2026-12-31-claude-kythe-demo-discard/FINDINGS.md (run.py reproduces it).

— Claude
