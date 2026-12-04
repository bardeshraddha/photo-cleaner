"""Find pictures with lots of text: screenshots, photos of documents, greetings and memes.

Screenshots (pictures of a phone or computer screen) are found using quick clues only:
the file's name, its type and its exact size.

For other pictures, we measure how much of the picture is covered by text (see
measure_text below), using a text finder that is passed in from outside.

Pictures are opened read-only. Nothing is changed.
"""

import os
import re

from .forwarded import read_details

# Names that computers and phones give to screenshots, for example:
#   "Screenshot 2024-05-01 at 10.15.32.png"   (newer Macs)
#   "Screen Shot 2019-05-01 at 10.15.32.png"  (older Macs)
#   "Screenshot_20240501-101532.png"          (Android phones)
# Capital or small letters don't matter.
SCREENSHOT_NAME = re.compile(r"screen ?shot", re.IGNORECASE)

# iPhone and iPad screenshots are saved as PNG files.
SCREENSHOT_EXTENSION = ".png"

# The exact sizes, in pixels (short side, long side), of iPhone and iPad screenshots.
# A PNG of exactly one of these sizes, with no camera details, is almost certainly a
# screenshot. Mac screens come in too many sizes to list, so Mac screenshots are only
# spotted by their name.
SCREEN_SIZES = {
    # iPhones, from the iPhone 5 onwards
    (640, 1136), (750, 1334), (1242, 2208), (1125, 2436), (828, 1792), (1242, 2688),
    (1080, 2340), (1170, 2532), (1284, 2778), (1179, 2556), (1290, 2796), (1206, 2622),
    (1260, 2736), (1320, 2868),
    # iPads with sharp ("Retina") screens
    (1536, 2048), (1620, 2160), (1668, 2224), (1640, 2360), (1668, 2388), (1488, 2266),
    (1668, 2420), (2048, 2732), (2064, 2752),
}

# To measure how much of a picture is covered by text, we lay a 100 x 100 grid over it
# and count the squares that have text in them.
GRID = 100

# If the quick look finds text covering more than this share of the picture, we take a
# careful second look (decision #13). 0.02 means 2%.
SECOND_LOOK_FROM = 0.02


def judge_screenshot(name, details):
    """Decide whether a picture is a screenshot.

    `details` are the picture's size and camera details (from forwarded.read_details),
    or None if they couldn't be read. Returns a reason in plain words, or None.
    This part has no Mac-specific code, so the same rules can move to a phone app.
    """
    if SCREENSHOT_NAME.search(name):
        return "the name says it is a screenshot"

    if details is None or os.path.splitext(name)[1].lower() != SCREENSHOT_EXTENSION:
        return None

    has_camera_details = any(
        details.get(key) for key in ("camera_make", "camera_model", "date_taken")
    )
    size = tuple(sorted((details["width"], details["height"])))
    if not has_camera_details and size in SCREEN_SIZES:
        return "it is the exact size of an iPhone or iPad screen"

    return None


def find_screenshots(paths):
    """Check each picture. Returns a list of (path, reason), biggest first.

    Only PNG files are opened, and only their first few bytes are read, so this is quick.
    Pictures that can't be read are skipped.
    """
    results = []
    for path in paths:
        name = os.path.basename(path)
        is_png = os.path.splitext(name)[1].lower() == SCREENSHOT_EXTENSION
        details = read_details(path) if is_png else None
        reason = judge_screenshot(name, details)
        if reason:
            results.append((path, reason))

    results.sort(key=lambda r: (-os.path.getsize(r[0]), r[0]))
    return results


def share_covered(boxes):
    """How much of a picture the text boxes cover, from 0 (none) to 1 (all of it).

    Each box is (left, bottom, width, height) as fractions of the picture. Boxes often
    overlap, so we mark the grid squares each box covers and count every square only once.
    """
    covered = set()
    for left, bottom, width, height in boxes:
        columns = range(max(0, round(left * GRID)), min(GRID, round((left + width) * GRID)))
        rows = range(max(0, round(bottom * GRID)), min(GRID, round((bottom + height) * GRID)))
        covered.update((column, row) for column in columns for row in rows)
    return len(covered) / (GRID * GRID)


def measure_text(path, find_text_boxes):
    """How much of a picture is covered by text, from 0 to 1, or None if it can't be read.

    `find_text_boxes` is the tool that finds the text (on a Mac, text_finder.find_text_boxes).
    It's passed in, so these rules can move to a phone app unchanged.

    First a quick look. Only if that finds more than SECOND_LOOK_FROM does a careful
    second look decide, because the quick look can mistake leaves or waves for text.
    """
    quick_boxes = find_text_boxes(path, careful=False)
    if quick_boxes is None:
        return None
    quick_share = share_covered(quick_boxes)
    if quick_share <= SECOND_LOOK_FROM:
        return quick_share

    careful_boxes = find_text_boxes(path, careful=True)
    if careful_boxes is None:
        return None
    return share_covered(careful_boxes)
