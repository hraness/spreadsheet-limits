## Scientific manuscripts

Read [Scientific writing](.agents/skills/scientific-writing/SKILL.md) before drafting or revising the manuscript, abstract, figures, or submission metadata. Write for biologists and publishing editors who have never seen the analysis. Check each main claim against the frozen data and code, give the denominator and outcome in plain language, and distinguish a screening signal from a verified effect on a result. Keep author declarations and the AI-use disclosure aligned with the author-approved version.

## Release checks

From the repository root run `npm ci`, `npm run check`, then `node_modules/.bin/ra map`.
Replay the project reader with `host-run --mode=shared --lane=browser --label=spreadsheet-evidence -- node_modules/.bin/ra walk read-evidence` on Hraness machines. Elsewhere use `node_modules/.bin/ra walk read-evidence`. The runner uses Node 22.18+, a loopback port, and the pinned Playwright headless Chromium. Install its browser on a fresh runner with `node_modules/.bin/playwright-core install chromium`. It starts a temporary static server, checks the citation-ranking-to-source journey without JavaScript, exercises inventory recovery and closes the browser. It uses public aggregate audit records.

The journey also checks the correction workbooks on a phone without JavaScript and filters the inventory to the study whose full published catalogue was recovered.

The release is published from `main:/docs`. Rebuild with `npm run build`. The PDF command and data replays are in the README. Use a pull request for main-branch changes.
