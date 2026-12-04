"""The starting point. Run with:  python3 -m photo_cleaner "/path/to/photo folder" """

import os
import sys

try:
    from .forwarded import find_forwarded
    from .text_heavy import find_screenshots, find_text_heavy
except ImportError:
    print("Photo Cleaner needs a free add-on called Pillow to look inside pictures.")
    print("To install it, type this and press Return:")
    print("  python3 -m pip install --user Pillow")
    sys.exit(1)

try:
    from .text_finder import find_text_boxes
except ImportError:
    # Without Apple's text finder add-on, everything else still works.
    # The report explains how to add it.
    find_text_boxes = None

from .duplicates import find_duplicates
from .report import build_report
from .scan import find_photos

# Looking for text is the slow part, so we show how far along it is every this many pictures.
PROGRESS_EVERY = 100


def show_progress(done, total):
    """Tell the person how far along the text check is."""
    if done % PROGRESS_EVERY == 0 or done == total:
        print(f"  Looked for text in {done:,} of {total:,} pictures...")


def main(args):
    """Check one folder and print the report. Returns 0 if all went well, 1 if not."""
    if len(args) != 1:
        print("Please tell me which folder to check, like this:")
        print('  python3 -m photo_cleaner "/path/to/photo folder"')
        return 1

    folder = os.path.expanduser(args[0])
    if not os.path.isdir(folder):
        print(f'I couldn\'t find a folder called "{args[0]}".')
        print("Please check the spelling. Tip: you can drag the folder into this window")
        print("to fill in its location for you.")
        return 1

    print("Checking your photos. Large folders can take a few minutes...")
    try:
        photos = find_photos(folder)
        groups = find_duplicates(photos)
        forwarded = find_forwarded(folder, photos)
        screenshots = find_screenshots(photos)
        text_heavy = None
        if find_text_boxes:
            already_listed = {path for path, _ in screenshots}
            text_heavy = find_text_heavy(photos, find_text_boxes, already_listed, show_progress)
    except KeyboardInterrupt:
        print("\nStopped. Nothing has been changed.")
        return 1

    print()
    print(build_report(folder, len(photos), groups, forwarded, screenshots, text_heavy))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
