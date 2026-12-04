"""Automatic checks for measuring text in pictures. Run with:  python3 -m unittest discover tests"""

import os
import tempfile
import unittest

from PIL import Image, ImageDraw, ImageFont

from photo_cleaner.text_heavy import SECOND_LOOK_FROM, measure_text, share_covered

try:
    from photo_cleaner.text_finder import find_text_boxes
    HAVE_APPLE_TEXT_FINDER = True
except ImportError:
    HAVE_APPLE_TEXT_FINDER = False

FONT = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"


class PretendTextFinder:
    """Stands in for Apple's tool: gives back the boxes we choose and notes each look."""

    def __init__(self, quick, careful):
        self.boxes = {False: quick, True: careful}
        self.looks = []

    def __call__(self, path, careful=False):
        self.looks.append("careful" if careful else "quick")
        return self.boxes[careful]


class MeasureTextRulesTest(unittest.TestCase):

    def test_share_covered_adds_up_the_boxes(self):
        self.assertEqual(share_covered([]), 0)
        self.assertEqual(share_covered([(0, 0, 1, 1)]), 1)
        self.assertEqual(share_covered([(0, 0, 0.5, 1)]), 0.5)

    def test_overlapping_boxes_are_counted_once(self):
        self.assertEqual(share_covered([(0, 0, 0.5, 1), (0, 0, 0.5, 1)]), 0.5)

    def test_boxes_reaching_past_the_edge_are_trimmed(self):
        self.assertEqual(share_covered([(0.5, 0, 0.8, 1)]), 0.5)

    def test_little_text_needs_no_second_look(self):
        finder = PretendTextFinder(quick=[(0, 0, 0.1, 0.1)], careful=None)

        self.assertEqual(measure_text("photo.jpg", finder), 0.01)
        self.assertEqual(finder.looks, ["quick"])

    def test_careful_look_overrules_a_false_match(self):
        # Like the Maui beach photo: the quick look mistook the family for text.
        finder = PretendTextFinder(quick=[(0.3, 0.2, 0.4, 0.2)], careful=[])

        self.assertEqual(measure_text("beach.jpg", finder), 0)
        self.assertEqual(finder.looks, ["quick", "careful"])

    def test_careful_look_confirms_real_text(self):
        finder = PretendTextFinder(quick=[(0.1, 0.8, 0.8, 0.1)],
                                   careful=[(0.1, 0.8, 0.8, 0.1), (0.2, 0.6, 0.6, 0.1)])

        self.assertAlmostEqual(measure_text("greeting.jpg", finder), 0.14)

    def test_unreadable_picture_gives_none(self):
        self.assertIsNone(measure_text("broken.jpg", PretendTextFinder(quick=None, careful=None)))


@unittest.skipUnless(HAVE_APPLE_TEXT_FINDER, "Apple's text finder add-on isn't installed")
class AppleTextFinderTest(unittest.TestCase):

    def setUp(self):
        # Each test gets a brand-new practice folder, thrown away automatically afterwards.
        practice = tempfile.TemporaryDirectory()
        self.addCleanup(practice.cleanup)
        self.folder = practice.name

    def make_picture(self, name, lines=()):
        """Create a white practice picture, with big black text if `lines` are given."""
        path = os.path.join(self.folder, name)
        picture = Image.new("RGB", (1000, 1000), "white")
        draw = ImageDraw.Draw(picture)
        font = ImageFont.truetype(FONT, 90)
        for number, line in enumerate(lines):
            draw.text((60, 100 + number * 160), line, font=font, fill="black")
        picture.save(path)
        return path

    def snapshot(self):
        """Every file in the practice folder, with its contents and last-changed time."""
        result = {}
        for name in os.listdir(self.folder):
            path = os.path.join(self.folder, name)
            with open(path, "rb") as f:
                result[path] = (f.read(), os.path.getmtime(path))
        return result

    def test_text_is_found_by_both_looks(self):
        path = self.make_picture("greeting.png", ["Good morning", "Have a lovely day", "God bless you"])

        self.assertTrue(find_text_boxes(path, careful=False))
        self.assertTrue(find_text_boxes(path, careful=True))
        self.assertGreater(measure_text(path, find_text_boxes), SECOND_LOOK_FROM)

    def test_plain_picture_has_no_text(self):
        path = self.make_picture("plain.png")

        self.assertEqual(find_text_boxes(path), [])
        self.assertEqual(measure_text(path, find_text_boxes), 0)

    def test_damaged_picture_is_skipped_quietly(self):
        path = os.path.join(self.folder, "broken.jpg")
        with open(path, "wb") as f:
            f.write(b"this is not really a picture")

        self.assertIsNone(find_text_boxes(path))
        self.assertIsNone(measure_text(path, find_text_boxes))

    def test_check_does_not_change_any_file(self):
        self.make_picture("greeting.png", ["Good morning"])
        self.make_picture("plain.png")
        before = self.snapshot()

        for path in before:
            measure_text(path, find_text_boxes)

        self.assertEqual(self.snapshot(), before)


if __name__ == "__main__":
    unittest.main()
