# Owner action list (only genuine outstanding decisions)

Updated 27 Nov 2026. Items are removed when done. Completed items are not repeated: YouTube sign-in, channel confirmation, the dry-run worker install, the 6:30 PM Hindi slot, the YouTube token transfer to the VPS (health check: channel match, 27 Nov), the server location (Singapore), the legal-page wording (final, publishable in PR #47) and the business mailbox contact@twomarketledger.com (created, DNS configured by the owner, and tested both ways on 27 Nov) are all done.

## Google verification (legal pages, Option B)
1. **Root SSH key `shadi-codex-windows-20261021`:** confirm it's yours, or have it removed. Optional: approve key-only SSH login.
2. **Approve Claude Code's Option B runbook** (#49), then the deployment.
3. **After the three pages are live** (and from about 5 AM on 28 Nov), follow the Google branding steps in `ops/google/GOOGLE_VERIFICATION_AND_SEO.md` §5 (PR #47) and submit verification.

## YouTube
4. **Review Codex's private test video** (`TML-TEST-20261128-01`, when posted on #17), then approve the single private upload test.
5. **After the test passes:** approve or change the English and Hindi publishing workflow (`ops/VIDEO_PUBLISHING_WORKFLOW_PROPOSAL.md`). Public automatic publishing stays off until then.

## Content decisions (each item individually)
6. **Articles:**
    - batch 1 (8, PDF of 27 Nov);
    - batch 2 (3: global financial crisis, emergency buffer, reading an official release);
    - batch 3 (3: Federal Reserve dual mandate, why Australia targets 2–3% inflation, how unemployment is measured).
7. **Evergreen Ready posts:** E01–E07.
8. **Nvidia correction** (separate PDF): approve, change, delete or leave. Edits to native posts are made by you in Meta Business Suite.

## Records
9. **Links for published videos not yet recorded:** TML-YT-001 (all platforms), TML-YT-002 on YouTube and TikTok. This is needed so they can never be reposted.

_Optional, no deadline:_ exception-email alerts from the VPS (the privacy wording already matches today's behaviour, so this isn't needed for Google).

## Strategy v3.0 (updated 2 Dec 2026, evening; only genuine open items)
A. **Allow research hosts in the "Two Market Ledger" cloud environment** (the Tech Update / Everyday AI package routine runs there; its 2 Dec test could not open YouTube or any news site). On claude.ai/code: open the environment menu (session title bar, or Settings → Environments) → "Two Market Ledger" → **Edit** → **Network access** (Limited) → **Allowed domains** → add one per line, keep "Allow package managers" ticked → **Save**:
   `www.youtube.com`, `lapaasvoice.com`, `www.abc.net.au`, `www.bbc.com`, `www.cnbc.com`, `www.reuters.com`, `apnews.com`, `www.aljazeera.com`, `www.livemint.com`, `economictimes.indiatimes.com`, `www.sbs.com.au`
   Before Friday 4 Dec 10:37 AM if possible; the first run afterwards verifies the Lapaas feed. (The Daily Brief runs in a built-in environment that has no editable settings; it reads Lapaas leads from the register instead.)
B. **Tech Update playlist link:** YouTube Studio → Content → Playlists → "Tech Update" → copy its link. Nothing in our records holds the ID (`ops/YOUTUBE_PLAYLISTS.md`). Alternative: Claude Code on the VPS runs the new read-only `tmlpub.cli playlists`.
C. **A production machine on release days:** Claude Code (or OpenCode after 3 PM) needs the Mac or Windows laptop on to render: Fri 4 Dec (Tech Update 1) and Sun 6 Dec (Everyday AI Ep 1, package ready now). Start with `python3 tools/prodqueue.py list --agent claude-code --device mac`.
D. **Approve each finished video** (exact file) and **upload it manually** to Instagram, Facebook, X, TikTok and YouTube Studio from its `upload-<contentId>.md` package, until you decide otherwise. To automate YouTube later: approve the private upload test, then public activation of the VPS worker (items 4–5 above).
E. **Windows laptop qualification** (when convenient): one short render compared side by side with the Mac (`production/README.md`). Until it passes, Windows takes no production work.
