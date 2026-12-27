# James Eduard Cybersecurity News Automation

Private GitHub Actions starter for HK, PH, JP, SG, MY and global cybersecurity news. Every six hours, discover RSS candidates, create **WordPress drafts only**, render dark JE-branded landscape and square graphics using Chromium, upload both images, assign featured image, and optionally notify Teams and email. Light version available with `images.py --light` (not automatically generated).

## Setup
1. Create private repo `pir8g33k/cybersecurity-news-automation` and upload all files, including hidden `.github/workflows/drafts.yml`.
2. WordPress on CWP: create a dedicated account with permission to create posts and upload media, and an Application Password. Ensure HTTPS and REST API authentication work.
3. GitHub Settings > Secrets and variables > Actions: `WP_URL=https://www.jameseduard.com`, `WP_USER`, `WP_APP_PASSWORD`, `OPENAI_API_KEY`.
4. Optional Teams: `TEAMS_WORKFLOW_URL` (the endpoint must accept `{"text":"..."}`); optional email via SendGrid: `SENDGRID_API_KEY`, `ALERT_EMAIL_TO`, `ALERT_EMAIL_FROM` (verified sender).
5. Actions > Cybersecurity news drafts and graphics > Run workflow. Inspect WordPress draft and media before enabling the schedule.

## Local graphics demo
`pip install -r requirements.txt && python -m playwright install chromium`

`python images.py --outdir preview --title 'Security incident under investigation' --summary 'Authorities are investigating a reported security incident.' --region PH --date '27 DEC 2026' --topic 'CYBER WATCH'`

## Limitations / next production improvements
- Google News RSS is a discovery feed, not an authoritative verification source; may change or throttle. The LLM sees snippets only, **not full verified source material**. Never publish drafts without checking primary sources and dates.
- The image renderer intentionally uses exact HTML text instead of AI artwork to avoid distorted words and statistics. Add unique AI illustrations later if desired.
- Headlines can differ for the same incident: slug deduplication is not semantic incident deduplication.
- Square image is uploaded to Media Library but Open Graph plugin metadata is not automatically assigned; configure Rank Math/Yoast or equivalent manually.
- Social captions are not yet generated; Teams and SendGrid only work after configuration.
- Default maximum 3 drafts/run. No automatic publication. API use may incur fees.
- If media upload fails after post creation, the draft remains and needs manual repair.
- Do not commit secrets or publish unverified incident details.

Original HTML samples are preserved under templates for design reference. Generated assets follow a simplified matching brand system.
