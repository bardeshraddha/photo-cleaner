"""Find pictures with lots of text: screenshots, photos of documents, greetings and memes.

Screenshots (pictures of a phone or computer screen) are found using quick clues only:
the file's name, its hidden "Screenshot" label, its type and its exact size.

For other pictures, we measure how much of the picture is covered by text (see
measure_text below), using a text finder that is passed in from outside. Pictures
covered in text are then sorted by their camera details:
  - with camera details:     the person took it, so it's a photo of a document.
  - without camera details:  it came from somewhere else, so it's a greeting or meme.

Pictures are opened read-only. Nothing is changed.
"""

import os
import re

from .forwarded import read_details

# The two kinds of picture covered in text.
GREETING = "greeting"   # greetings, memes and quotes
DOCUMENT = "document"   # photos of bills, letters, receipts and other pages

# Names that computers and phones give to screenshots, for example:
#   "Screenshot 2024-05-01 at 10.15.32.png"   (newer Macs and iPhones)
#   "Screen Shot 2019-05-01 at 10.15.32.png"  (older Macs)
#   "Screenshot_20240501-101532.png"          (Android phones)
# Capital or small letters don't matter.
SCREENSHOT_NAME = re.compile(r"screen ?shot", re.IGNORECASE)

# iPhones write this word into a screenshot's hidden details.
SCREENSHOT_LABEL = "screenshot"

# iPhone and iPad screenshots are saved as PNG files.
SCREENSHOT_EXTENSION = ".png"

# The exact sizes, in pixels (short side, long side), of iPhone and iPad screenshots.
# A PNG of exactly one of these sizes, with no camera make or model, is almost certainly
# a screenshot. Mac screens come in too many sizes to list, so Mac screenshots are only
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

# A picture is "covered in text" if text covers at least this share of it (decisions #14
# and #16). 0.04 means 4%. In our tests, real photos scored under 2%, and the lowest real
# greeting (an ornate Diwali picture, mostly artwork) scored 5.1%.
TEXT_HEAVY_FROM = 0.04

# HEIC is the iPhone camera's own format, so a HEIC picture is the person's own photo
# (decision #7). Pillow can't read HEIC details, so we don't try.
CAMERA_FORMAT = ".heic"


def has_camera_details(details):
    """True if a picture has any camera details: the camera's make or model, or the date taken."""
    return any(details.get(key) for key in ("camera_make", "camera_model", "date_taken"))


def as_text(value):
    """Turn a hidden detail into plain text. Some are stored as raw bytes, some are missing."""
    if isinstance(value, bytes):
        return value.decode("utf-8", "ignore")
    return str(value or "")


def judge_screenshot(name, details):
    """Decide whether a picture is a screenshot.

    `details` are the picture's size and hidden details (from forwarded.read_details),
    or None if they couldn't be read. Returns a reason in plain words, or None.
    This part has no Mac-specific code, so the same rules can move to a phone app.
    """
    if SCREENSHOT_NAME.search(name):
        return "the name says it is a screenshot"

    if details is None or os.path.splitext(name)[1].lower() != SCREENSHOT_EXTENSION:
        return None

    labels = as_text(details.get("description")) + " " + as_text(details.get("user_comment"))
    if SCREENSHOT_LABEL in labels.lower():
        return "it is labelled as a screenshot"

    # iPhone screenshots have a "date taken", but never a camera make or model,
    # so only those two count as camera details here (decision #16).
    from_a_camera = details.get("camera_make") or details.get("camera_model")
    size = tuple(sorted((details["width"], details["height"])))
    if not from_a_camera and size in SCREEN_SIZES:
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


def judge_text_picture(share, camera_details):
    """Decide what kind of text picture this is: GREETING, DOCUMENT, or None.

    `share` is how much of the picture is covered by text (from measure_text).
    `camera_details` is True if the person took the picture with their own camera.
    This part has no Mac-specific code, so the same rules can move to a phone app.
    """
    if share is None or share < TEXT_HEAVY_FROM:
        return None
    return DOCUMENT if camera_details else GREETING


def find_text_heavy(paths, find_text_boxes, skip=(), progress=None):
    """Find pictures covered in text. Returns a list of (path, kind), biggest first.

    `skip` are pictures not to check (screenshots, which are already listed).
    `progress`, if given, is told after each picture how many have been checked so far,
    so the person can see the tool is still working.
    Pictures that can't be read are skipped.
    """
    skip = set(skip)
    to_check = [path for path in paths if path not in skip]
    results = []
    for number, path in enumerate(to_check, start=1):
        if os.path.splitext(path)[1].lower() == CAMERA_FORMAT:
            camera_details = True
        else:
            details = read_details(path)
            camera_details = None if details is None else has_camera_details(details)

        if camera_details is not None:
            kind = judge_text_picture(measure_text(path, find_text_boxes), camera_details)
            if kind:
                results.append((path, kind))

        if progress:
            progress(number, len(to_check))

    results.sort(key=lambda r: (-os.path.getsize(r[0]), r[0]))
    return results
