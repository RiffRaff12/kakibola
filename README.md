# KakiBola Session Post Automation

A CLI tool that automates Instagram post generation and publishing after every football session — eliminating the manual Canva → export → post workflow.

## What It Does

After a football session, drop photos into the input folders and run one command. The script:

1. Generates a branded session image (group photo + KakiBola logo + session number)
2. Opens the image in Preview for review
3. Posts it to Instagram as a single photo with caption `Session #N 📸`
4. Posts the action shots as an Instagram carousel with caption `Session #N highlights ⚽`
5. Archives all photos to `archive/session-N/`
6. Increments the session counter

No more opening Canva, manually updating templates, or posting two separate Instagram posts by hand.

## Requirements

- Python 3.9+
- macOS (uses Preview for image review)
- Meta Business Account with Instagram linked
- Long-lived Meta Graph API access token

## Setup

**1. Clone the repo and install dependencies:**

```bash
git clone https://github.com/RiffRaff12/kakibola.git
cd kakibola
pip install -r requirements.txt
```

**2. Configure your credentials:**

Create a `.env` file in the project root:

```
INSTAGRAM_USER_ID=your_instagram_business_account_id
META_ACCESS_TOKEN=your_long_lived_access_token
```

> Long-lived tokens expire after 60 days. You'll need to refresh the token manually when it expires.

**3. Verify assets are in place:**

```
assets/
├── KakiBola_Primary_Linear_noBG.png
└── fonts/
    ├── Sniglet-Regular.ttf
    └── Sniglet-ExtraBold.ttf
```

## Usage

**1. Drop photos into the input folders:**

```
group/      ← one group photo
action/     ← one or more action shots for the carousel
```

**2. Run the script:**

```bash
./post-session.sh
```

Or directly with Python:

```bash
python main.py
```

**3. Review the generated image in Preview, then confirm to post.**

## Output

- **Generated image:** 1350×1080px portrait (Instagram 4:5 format), saved to Desktop
- **Instagram posts:** single group photo + action shots carousel
- **Archive:** all input photos moved to `archive/session-N/group/` and `archive/session-N/action/`

## Project Structure

```
kakibola/
├── src/
│   ├── image_composer.py     # Image generation and overlay
│   ├── session_counter.py    # Session number persistence
│   └── archiver.py           # Photo archival
├── tests/                    # 16 pytest tests
├── assets/                   # Logo and fonts
├── group/                    # Input: group photos
├── action/                   # Input: action shots
├── archive/                  # Output: archived photos by session
├── session.json              # Current session counter
└── .env                      # API credentials (not committed)
```

## Tech Stack

- **[Pillow](https://python-pillow.org/)** — image composition
- **[requests](https://requests.readthedocs.io/)** — Meta Graph API calls
- **[python-dotenv](https://github.com/theskumar/python-dotenv)** — environment variable management
- **Meta Graph API** — Instagram publishing

## Running Tests

```bash
pytest
```

## Out of Scope

- WhatsApp Community automated posting
- Scheduled/future-dated posts
- Video posts or Instagram Stories
- Any UI beyond the Terminal CLI
- Multi-account support
