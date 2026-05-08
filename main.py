import os
import subprocess
import sys
from pathlib import Path

from dotenv import load_dotenv

from src import archiver, image_composer, session_counter, token_manager
from src.instagram_publisher import post_carousel, post_single

ROOT = Path(__file__).parent
GDRIVE = Path(os.environ["GDRIVE_ROOT"])
GROUP_DIR = GDRIVE / "group"
ACTION_DIR = GDRIVE / "action"
ARCHIVE_DIR = GDRIVE / "archive"
LOGO = ROOT / "assets" / "KakiBola_Primary_Linear_noBG.png"
SESSION_FILE = ROOT / "session.json"
DESKTOP = Path.home() / "Desktop"


def _get_images(folder: Path) -> list[Path]:
    return sorted(p for p in folder.iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"})


def main() -> None:
    load_dotenv()
    ig_user_id = os.environ["INSTAGRAM_USER_ID"]
    token = os.environ["META_ACCESS_TOKEN"]
    app_id = os.environ["META_APP_ID"]
    app_secret = os.environ["META_APP_SECRET"]
    imgbb_key = os.environ["IMGBB_API_KEY"]

    token = token_manager.refresh(token, app_id, app_secret, ROOT / ".env")
    print("Token refreshed.")

    group_photos = _get_images(GROUP_DIR)
    action_photos = _get_images(ACTION_DIR)

    if not group_photos:
        sys.exit("No photo found in group/ — drop one in and try again.")

    session_n = session_counter.get_current(SESSION_FILE)
    output = DESKTOP / f"session-{session_n}.jpg"

    print(f"Composing Session #{session_n} image...")
    image_composer.compose(group_photos[0], LOGO, session_n, output)

    subprocess.run(["open", "-a", "Preview", str(output)])
    answer = input("Image looks good? Post to Instagram? [y/n]: ").strip().lower()
    if answer != "y":
        sys.exit("Aborted — nothing posted.")

    print("Posting group photo...")
    post_single(output, f"Session #{session_n} 📸", ig_user_id, token, imgbb_key)
    print("Group photo posted.")

    if action_photos:
        print(f"Posting {len(action_photos)} action shots as carousel...")
        post_carousel(action_photos, f"Session #{session_n} highlights ⚽", ig_user_id, token, imgbb_key)
        print("Carousel posted.")
    else:
        print("No action photos found — skipping carousel.")

    print("Archiving photos...")
    archiver.archive(session_n, GROUP_DIR, ACTION_DIR, ARCHIVE_DIR)

    session_counter.increment(SESSION_FILE)
    print(f"Done! Session #{session_n} posted. Next session will be #{session_n + 1}.")


if __name__ == "__main__":
    main()
