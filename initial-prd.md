# PRD: Kakibola Session Post Automation

## Problem Statement

After every football session, the group organiser manually performs a repetitive multi-step workflow: opening Canva on their phone, updating a template with the session number and group photo, exporting the image, posting two separate Instagram posts (a single group photo and an action shots carousel), and sharing the image to WhatsApp. This takes significant time and effort after every session, and is prone to forgetting steps or posting with the wrong session number.

---

## Solution

A local CLI script (`post-session.sh`) that the organiser runs on their Mac after dropping session photos into designated folders. The script auto-generates the branded session image (group photo + KAKIBOLA logo + session number), opens it for review, then posts both Instagram posts automatically. Photos are archived after a successful run and the session counter increments automatically.

---

## User Stories

1. As an organiser, I want to drop photos into a `group/` folder so that the script knows which photo to use as the session image background.
2. As an organiser, I want to drop action shot photos into an `action/` folder so that the script knows which photos to include in the carousel post.
3. As an organiser, I want to run a single command (`./post-session.sh`) so that the entire post workflow is triggered without navigating multiple apps.
4. As an organiser, I want the script to automatically read the current session number from a file so that I never have to remember or manually type it.
5. As an organiser, I want the session number to auto-increment after a successful post so that the next run is always ready with the correct number.
6. As an organiser, I want the KAKIBOLA logo PNG to be overlaid at the top of the group photo so that the branding is consistent with my existing template.
7. As an organiser, I want "SESSION #42" rendered in Sniglet font with a white fill and dark outline at the bottom of the image so that the output matches my current Canva design.
8. As an organiser, I want the generated image to open in Preview automatically so that I can review it before anything is posted publicly.
9. As an organiser, I want a `y/n` confirmation prompt in Terminal so that I can abort if the image looks wrong before it's sent to Instagram.
10. As an organiser, I want the generated image saved to my Desktop so that I can easily grab it to share to WhatsApp manually.
11. As an organiser, I want the script to post the generated session image as a single Instagram post so that my followers see the branded group photo.
12. As an organiser, I want the Instagram caption for the group photo post to follow the format "Session #42 📸" so that it is consistent across all sessions.
13. As an organiser, I want the action shots posted as an Instagram carousel so that followers can swipe through multiple photos from the session.
14. As an organiser, I want the Instagram caption for the carousel post to follow the format "Session #42 highlights ⚽" so that it is consistent across all sessions.
15. As an organiser, I want both Instagram posts to be made from my Creator account so that they appear on my existing profile.
16. As an organiser, I want the used photos to be archived to `archive/session-42/` after a successful run so that the input folders are clean and ready for the next session.
17. As an organiser, I want the archive folder to be named with the session number so that I can easily find past session photos.
18. As an organiser, I want to be notified in Terminal if any step fails (image generation, Instagram post 1, Instagram post 2) so that I can retry without losing progress.
19. As an organiser, I want the session counter to only increment after all steps succeed so that a partial failure doesn't skip a session number.
20. As an organiser, I want a first-time setup guide so that I can configure my Meta API credentials and folder paths without guessing.

---

## Implementation Decisions

**Modules:**

- **Image Composer** — accepts a group photo path, KAKIBOLA logo PNG path, session number, and output path. Composites the three layers (photo → logo → text) using Pillow. Renders "SESSION #42" in Sniglet (downloaded from Google Fonts) with white fill and black stroke, positioned bottom-centre. Returns the output image path.

- **Session Counter** — reads and writes `session.json` (`{"current": 42}`). Exposes `get_current()` and `increment()`. Increment is only called after confirmed successful posting.

- **Instagram Publisher** — wraps the Meta Graph API. Accepts an image path + caption for single-image posts, and a list of image paths + caption for carousel posts. Handles container creation, polling for readiness, and publish steps as required by the API. Requires a long-lived User Access Token and Instagram Business Account ID stored in a `.env` file.

- **CLI Orchestrator** (`post-session.sh` / `main.py`) — coordinates the full pipeline: validate input folders → compose image → open Preview → confirm prompt → publish single post → publish carousel → archive photos → increment counter.

- **Archiver** — moves contents of `group/` and `action/` into `archive/session-{N}/group/` and `archive/session-{N}/action/` after successful publish.

**Architecture decisions:**
- Python is the implementation language (Pillow, requests, python-dotenv).
- Sniglet font downloaded once to a local `assets/fonts/` directory.
- KAKIBOLA logo PNG stored in `assets/`.
- Meta Graph API used directly via `requests` (no third-party Instagram SDK).
- `.env` file holds `INSTAGRAM_USER_ID` and `META_ACCESS_TOKEN`.
- No Canva API involvement — Canva is replaced entirely by the Image Composer module.
- No Google Photos API — photos are manually dropped into folders after syncing via Google Drive for Desktop.
- WhatsApp sharing remains manual; the generated image on Desktop serves as the handoff point.

---

## Testing Decisions

Good tests verify observable outputs and side effects — not internal implementation details like which Pillow method was called.

**Modules to test:**

- **Image Composer** — given a real group photo and logo PNG, assert the output image dimensions are correct, that pixel regions where the logo appears are non-transparent, and that the session number text is visually present (e.g. non-empty pixel region at the expected position). Test with different session numbers to ensure the text renders correctly.

- **Session Counter** — assert `get_current()` returns the value in the JSON file, assert `increment()` writes `current + 1` to disk, assert a missing file initialises to a default.

- **Archiver** — assert that after archiving, source folders are empty and destination paths contain the expected files with correct names.

- **Instagram Publisher** — test against the Meta API sandbox / test users where available. Unit-test request payloads by mocking `requests.post` and asserting correct endpoint URLs, headers, and body structure for single and carousel post flows.

---

## Out of Scope

- WhatsApp Community automated posting (API access is not practically available for community use).
- Scheduling posts for a future time (posts go out immediately on confirmation).
- Automatic photo selection from Google Photos (photos are always manually dropped into folders).
- Any UI beyond the Terminal CLI.
- Video posts or Instagram Stories.
- Analytics or engagement tracking.
- Multi-account support.

---

## Further Notes

- The Meta Graph API requires a Facebook Page linked to the Instagram Creator account (already configured).
- Long-lived access tokens expire after 60 days — a token refresh reminder or auto-refresh flow should be considered post-MVP.
- The Lazydog font (original Canva font) is likely Canva-exclusive; Sniglet from Google Fonts is the approved substitute.
- Session numbering initialises at 42 (next unposted session as of project start).
- The image aspect ratio should match Instagram's preferred portrait format (4:5 / 1080×1350px) for best feed display.
