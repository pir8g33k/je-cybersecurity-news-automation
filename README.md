# JE Cybersecurity News Automation v0.2.0 (development)

Draft-only cybersecurity news monitor for Hong Kong, Philippines, Japan, Singapore, Malaysia and global news. GitHub Actions runs every 6 hours. WordPress drafts include a dark JE featured image (1200x675) and an uploaded square social image (1080x1080). Outlook notifications use Microsoft Graph, replacing SendGrid; Teams Workflows webhook is optional.

## Setup
1. Commit these files at the root of private `pir8g33k/je-cybersecurity-news-automation` (preserve `.github/workflows/drafts.yml`).
2. WordPress: create a dedicated least-privilege automation account with post/media permissions and an Application Password. Ensure HTTPS REST API is reachable on your CWP-hosted WordPress site.
3. GitHub repository Settings > Secrets and variables > Actions: required `WP_URL`, `WP_USER`, `WP_APP_PASSWORD`, `OPENAI_API_KEY`.
4. Optional Outlook: `MS_TENANT_ID`, `MS_CLIENT_ID`, `MS_CLIENT_SECRET`, `OUTLOOK_SENDER`, `ALERT_EMAIL_TO`. Register a Microsoft Entra app, configure Graph Mail.Send application permission with admin consent, and restrict app mailbox scope to a dedicated authorized Exchange Online mailbox. Do not use your employer tenant for a personal blog without approval.
5. Optional Teams: `TEAMS_WORKFLOW_URL` (the flow must accept `{"text":"..."}`).
6. Actions > JE cybersecurity news drafts > Run workflow. Check logs, WordPress Drafts, Media Library and alerts before leaving the schedule enabled.

## Important limitations
- **Not production-verified.** Browser rendering requires Chromium installed by the workflow; the image renderer was syntax-checked, not end-to-end tested here.
- Google News RSS is only discovery. The AI receives feed snippets, **not verified full articles**. Verify primary sources and dates manually before publication.
- Duplicate prevention is by normalized headline hash, not semantic incident identity. Different headlines may still generate duplicates.
- Social image is uploaded but not automatically set as Open Graph image in SEO plugins. Social captions are not yet generated.
- Default maximum 3 drafts/run. No automatic publication. API costs may apply.
- If media upload fails, a partial WordPress draft can remain. Review logs and repair manually.
- Never commit secrets; keep GitHub repository private. Prefer a dedicated mailbox with scoped application permissions.
