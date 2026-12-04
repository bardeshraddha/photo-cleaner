"""Ask Apple's built-in text finder where the text is in a picture.

This is the Mac-specific part of finding text. It uses Apple's "Vision" tool, which is
built into every Mac and iPhone and works without the internet. The phone app would
replace this one file with the iPhone's own way of calling the same tool.

There are two ways of looking (see decision #13 in docs/decisions.md):
  - quick:    "find text" mode. Fast and works for any language, but it can mistake
              leaves, rocks or waves for text.
  - careful:  "read text" mode. Slower, but makes far fewer mistakes.

Only the *positions* of the text are passed back. In careful mode, Apple's tool works out
the words, but we never ask for them, so they are never seen, saved or shown.

Pictures are opened read-only. Nothing is changed.
"""

import objc
import Vision
from Foundation import NSURL


def find_text_boxes(path, careful=False):
    """Return the boxes around the text in a picture, or None if it can't be read.

    Each box is (left, bottom, width, height), measured as fractions of the picture,
    so (0, 0, 1, 1) would be the whole picture.
    """
    try:
        # Tidy up the memory Apple's tool uses after each picture, so big folders are fine.
        with objc.autorelease_pool():
            if careful:
                request = Vision.VNRecognizeTextRequest.alloc().init()
                request.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
                request.setUsesLanguageCorrection_(False)
            else:
                request = Vision.VNDetectTextRectanglesRequest.alloc().init()

            url = NSURL.fileURLWithPath_(path)
            handler = Vision.VNImageRequestHandler.alloc().initWithURL_options_(url, None)
            ok, _error = handler.performRequests_error_([request], None)
            if not ok:
                return None

            boxes = []
            for found in request.results() or []:
                box = found.boundingBox()
                boxes.append((box.origin.x, box.origin.y, box.size.width, box.size.height))
            return boxes
    except Exception:
        # A damaged or unusual file: skip it quietly rather than show a scary error.
        return None
