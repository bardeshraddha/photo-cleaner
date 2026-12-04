"""Automatic checks for finding screenshots. Run with:  python3 -m unittest discover tests"""

import os
import tempfile
import unittest

from PIL import Image

from photo_cleaner.duplicates import find_duplicates
from photo_cleaner.forwarded import find_forwarded
from photo_cleaner.report import build_report, human_size
from photo_cleaner.scan import find_photos
from photo_cleaner.text_heavy import find_screenshots

# The size of an iPhone 15 screenshot, in pixels.
IPHONE_SCREEN = (1179, 2556)


class FindScreenshotsTest(unittest.TestCase):

    def setUp(self):
        # Each test gets a brand-new practice folder, thrown away automatically afterwards.
        practice = tempfile.TemporaryDirectory()
        self.addCleanup(practice.cleanup)
        self.folder = practice.name

    def make_picture(self, name, size, camera=None, date_taken=None, label=None):
        """Create a small practice picture, optionally with camera details,
        a date taken, or a hidden label (stored the way iPhones store them)."""
        path = os.path.join(self.folder, name)
        details = Image.Exif()
        if camera:
            details[271] = "Apple"   # camera make
            details[272] = camera    # camera model
        camera_section = {}
        if date_taken:
            camera_section[36867] = date_taken                              # date taken
        if label:
            camera_section[37510] = b"ASCII\x00\x00\x00" + label.encode()   # note
        if camera_section:
            details[0x8769] = camera_section
        Image.new("RGB", size, "white").save(path, exif=details)
        return path

    def check(self):
        """Run the screenshot check, returning {file name: reason}."""
        results = find_screenshots(find_photos(self.folder))
        return {os.path.basename(path): reason for path, reason in results}

    def snapshot(self):
        """Every file in the practice folder, with its contents and last-changed time."""
        result = {}
        for current_folder, _, names in os.walk(self.folder):
            for name in names:
                path = os.path.join(current_folder, name)
                with open(path, "rb") as f:
                    result[path] = (f.read(), os.path.getmtime(path))
        return result

    def test_screenshot_names_are_found(self):
        for name in ["Screenshot 2024-05-01 at 10.15.32.png",   # newer Mac
                     "Screen Shot 2019-05-01 at 10.15.32.png",  # older Mac
                     "Screenshot_20240501-101532.jpg"]:         # Android
            self.make_picture(name, (800, 600))

        results = self.check()

        self.assertEqual(len(results), 3)
        self.assertTrue(all("name" in reason for reason in results.values()))

    def test_iphone_sized_png_is_found(self):
        # An iPhone screenshot copied to the Mac, with an ordinary name.
        self.make_picture("IMG_1234.PNG", IPHONE_SCREEN)

        self.assertIn("iPhone", self.check()["IMG_1234.PNG"])

    def test_sideways_iphone_screenshot_is_found(self):
        self.make_picture("IMG_1235.PNG", (2556, 1179))

        self.assertIn("IMG_1235.PNG", self.check())

    def test_screenshot_label_is_found(self):
        # Like the real iPhone screenshot in our test folder: a date taken and a
        # "Screenshot" label. The size doesn't matter when the label is there.
        self.make_picture("IMG_1238.PNG", (800, 600), date_taken="2026:12:04 14:05:06",
                          label="Screenshot")

        self.assertIn("labelled", self.check()["IMG_1238.PNG"])

    def test_iphone_sized_png_with_only_a_date_is_found(self):
        # A date taken alone doesn't make it a camera photo: iPhone screenshots have one too.
        self.make_picture("IMG_1239.PNG", IPHONE_SCREEN, date_taken="2026:12:04 14:05:06")

        self.assertIn("iPhone", self.check()["IMG_1239.PNG"])

    def test_png_of_another_size_is_not_listed(self):
        # Like a logo or a drawing saved from the internet.
        self.make_picture("logo.png", (800, 600))

        self.assertEqual(self.check(), {})

    def test_iphone_sized_jpg_is_not_listed(self):
        # iPhone screenshots are PNG files, so a JPG of the same size is something else.
        self.make_picture("IMG_1236.jpg", IPHONE_SCREEN)

        self.assertEqual(self.check(), {})

    def test_iphone_sized_png_with_camera_details_is_not_listed(self):
        self.make_picture("IMG_1237.PNG", IPHONE_SCREEN, camera="iPhone 15")

        self.assertEqual(self.check(), {})

    def test_damaged_picture_is_skipped_quietly(self):
        with open(os.path.join(self.folder, "broken.png"), "wb") as f:
            f.write(b"this is not really a picture")

        self.assertEqual(self.check(), {})

    def test_report_has_gentle_warning_and_counts_each_picture_once(self):
        # A screenshot saved twice: the copy is in BOTH lists.
        screenshot = self.make_picture("Screenshot 1.png", IPHONE_SCREEN)
        self.make_picture("Screenshot 1 copy.png", IPHONE_SCREEN)
        photos = find_photos(self.folder)

        report = build_report(self.folder, len(photos), find_duplicates(photos),
                              find_forwarded(self.folder, photos), find_screenshots(photos))

        self.assertIn("3. Screenshots", report)
        self.assertIn("like a ticket, a message or an address", report)
        # Two pictures in total, so the most that could be freed is two pictures' worth, not three.
        size = human_size(2 * os.path.getsize(screenshot))
        self.assertIn(f"Altogether, you could free up about {size}", report)
        self.assertTrue(report.endswith("Nothing has been deleted. This is only a list."))

    def test_check_does_not_change_any_file(self):
        self.make_picture("Screenshot 1.png", (800, 600))
        self.make_picture("IMG_1234.PNG", IPHONE_SCREEN)
        self.make_picture("IMG_2374.jpg", (3024, 4032), camera="iPhone 14 Pro")
        before = self.snapshot()

        self.check()

        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
