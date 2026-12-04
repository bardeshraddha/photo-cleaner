"""Automatic checks for finding greetings, memes and photos of documents.
Run with:  python3 -m unittest discover tests"""

import os
import tempfile
import unittest

from PIL import Image, ImageDraw, ImageFont

from photo_cleaner.forwarded import find_forwarded
from photo_cleaner.report import build_report, human_size
from photo_cleaner.scan import find_photos
from photo_cleaner.text_heavy import DOCUMENT, GREETING, find_screenshots, find_text_heavy

try:
    from photo_cleaner.text_finder import find_text_boxes
    HAVE_APPLE_TEXT_FINDER = True
except ImportError:
    HAVE_APPLE_TEXT_FINDER = False

FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


def pretend_text_finder(path, careful=False):
    """Stands in for Apple's tool. Pictures named "words" are a quarter covered in text,
    pictures named "sign" have a small patch of text, and the rest have none."""
    name = os.path.basename(path)
    if "words" in name:
        return [(0.1, 0.6, 0.8, 0.3)]
    if "sign" in name:
        return [(0, 0, 0.1, 0.1)]
    return []


class FindTextPicturesTest(unittest.TestCase):

    def setUp(self):
        # Each test gets a brand-new practice folder, thrown away automatically afterwards.
        practice = tempfile.TemporaryDirectory()
        self.addCleanup(practice.cleanup)
        self.folder = practice.name

    def make_picture(self, name, camera=None):
        """Create a small practice picture, optionally with camera details."""
        path = os.path.join(self.folder, name)
        details = Image.Exif()
        if camera:
            details[271] = "Apple"   # camera make
            details[272] = camera    # camera model
        Image.new("RGB", (600, 800), "lightyellow").save(path, exif=details)
        return path

    def check(self, skip=(), progress=None):
        """Run the text check, returning {file name: kind}."""
        results = find_text_heavy(find_photos(self.folder), pretend_text_finder, skip, progress)
        return {os.path.basename(path): kind for path, kind in results}

    def report(self, text_heavy="check"):
        """Run every check with the pretend text finder and return the report."""
        photos = find_photos(self.folder)
        screenshots = find_screenshots(photos)
        if text_heavy == "check":
            text_heavy = find_text_heavy(photos, pretend_text_finder, {p for p, _ in screenshots})
        return build_report(self.folder, len(photos), [], find_forwarded(self.folder, photos),
                            screenshots, text_heavy)

    def snapshot(self):
        """Every file in the practice folder, with its contents and last-changed time."""
        result = {}
        for name in os.listdir(self.folder):
            path = os.path.join(self.folder, name)
            with open(path, "rb") as f:
                result[path] = (f.read(), os.path.getmtime(path))
        return result

    def test_text_picture_without_camera_details_is_a_greeting(self):
        self.make_picture("words - good morning.jpg")

        self.assertEqual(self.check(), {"words - good morning.jpg": GREETING})

    def test_text_picture_with_camera_details_is_a_document(self):
        self.make_picture("words - bill.jpg", camera="iPhone 15")

        self.assertEqual(self.check(), {"words - bill.jpg": DOCUMENT})

    def test_heic_text_picture_is_a_document(self):
        # HEIC is the iPhone camera's own format, so the person took it.
        with open(os.path.join(self.folder, "words - letter.heic"), "wb") as f:
            f.write(b"pretend iPhone photo")

        self.assertEqual(self.check(), {"words - letter.heic": DOCUMENT})

    def test_photos_with_little_or_no_text_are_not_listed(self):
        self.make_picture("sign - bakery.jpg", camera="iPhone 15")
        self.make_picture("sign - shop.jpg")
        self.make_picture("family.jpg")

        self.assertEqual(self.check(), {})

    def test_screenshots_are_not_checked_again(self):
        screenshot = self.make_picture("words - Screenshot 1.png")

        self.assertEqual(self.check(skip={screenshot}), {})

    def test_damaged_picture_is_skipped_quietly(self):
        with open(os.path.join(self.folder, "words - broken.jpg"), "wb") as f:
            f.write(b"this is not really a picture")

        self.assertEqual(self.check(), {})

    def test_progress_is_reported(self):
        self.make_picture("words - good morning.jpg")
        self.make_picture("family.jpg")
        seen = []

        self.check(progress=lambda done, total: seen.append((done, total)))

        self.assertEqual(seen, [(1, 2), (2, 2)])

    def test_report_lists_greetings_documents_and_screenshots(self):
        self.make_picture("words - good morning.jpg")
        self.make_picture("words - bill.jpg", camera="iPhone 15")
        self.make_picture("Screenshot 1.png")

        report = self.report()

        self.assertIn("3. Screenshots and pictures covered in text", report)
        self.assertIn("Greetings, memes and quotes: 1 picture", report)
        self.assertIn("Photos of documents: 1 picture", report)
        self.assertIn("Screenshots: 1 picture", report)
        self.assertTrue(report.endswith("Nothing has been deleted. This is only a list."))

    def test_chat_app_greeting_moves_to_part_3_and_is_counted_once(self):
        greeting = self.make_picture("IMG-20240101-WA0004 words.jpg")
        family = self.make_picture("IMG-20240102-WA0005.jpg")

        report = self.report()
        part_2, part_3 = report.split("3. Screenshots and pictures covered in text")

        self.assertIn("WA0005", part_2)
        self.assertNotIn("WA0004", part_2)
        self.assertIn("WA0004", part_3)
        self.assertIn("listed in part 3 instead", part_2)
        total = os.path.getsize(greeting) + os.path.getsize(family)
        self.assertIn(f"Altogether, you could free up about {human_size(total)}", report)

    def test_report_explains_when_text_was_not_checked(self):
        self.make_picture("words - good morning.jpg")

        report = self.report(text_heavy=None)

        self.assertIn("weren't checked, because a free add-on is missing", report)
        self.assertIn("pyobjc-framework-Vision", report)
        self.assertTrue(report.endswith("Nothing has been deleted. This is only a list."))

    def test_check_does_not_change_any_file(self):
        self.make_picture("words - good morning.jpg")
        self.make_picture("words - bill.jpg", camera="iPhone 15")
        self.make_picture("family.jpg")
        before = self.snapshot()

        self.report()

        self.assertEqual(self.snapshot(), before)

    @unittest.skipUnless(HAVE_APPLE_TEXT_FINDER, "Apple's text finder add-on isn't installed")
    def test_apple_text_finder_spots_a_greeting(self):
        path = os.path.join(self.folder, "greeting.jpg")
        picture = Image.new("RGB", (1000, 1000), "white")
        draw = ImageDraw.Draw(picture)
        font = ImageFont.truetype(FONT, 90)
        for number, line in enumerate(["Good morning", "Have a lovely day", "God bless you"]):
            draw.text((60, 100 + number * 160), line, font=font, fill="black")
        picture.save(path)
        self.make_picture("plain.jpg")

        results = find_text_heavy(find_photos(self.folder), find_text_boxes)

        self.assertEqual(results, [(path, GREETING)])


if __name__ == "__main__":
    unittest.main()
