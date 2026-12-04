"""Turn the results into a friendly, easy-to-read message."""

import os

from .duplicates import extra_space
from .forwarded import PROBABLY, VERY_LIKELY
from .text_heavy import DOCUMENT, GREETING

# Lines in a group start after this much space, so the file names line up neatly.
INDENT = " " * 17


def human_size(num_bytes):
    """Show a size the way phones and Macs do, e.g. "2.1 MB" or "1.4 GB"."""
    if num_bytes >= 1000 ** 3:
        return f"{num_bytes / 1000 ** 3:.1f} GB"
    if num_bytes >= 1000 ** 2:
        return f"{num_bytes / 1000 ** 2:.1f} MB"
    return f"{num_bytes / 1000:.1f} KB"


def plural(count, word):
    """Return e.g. "1 photo" or "3 photos"."""
    return f"{count:,} {word}" + ("" if count == 1 else "s")


def build_report(folder, photo_count, groups, forwarded=(), screenshots=(), text_heavy=()):
    """Return the whole report as text, ready to print.

    `groups` are the identical photos (from duplicates.py).
    `forwarded` are the pictures from chat apps (from forwarded.py).
    `screenshots` are the screenshots (from text_heavy.py).
    `text_heavy` are the pictures covered in text (from text_heavy.py), or None if they
    weren't checked because Apple's text finder add-on is missing.
    """
    folder = os.path.abspath(folder)
    name = os.path.basename(folder) or folder
    parent = os.path.dirname(folder)

    def show(path):
        # Show paths starting from the folder's name, e.g. "Phone Backup/2023/IMG_0012.jpg".
        return os.path.relpath(os.path.abspath(path), parent)

    def blank_line():
        # Add an empty line to separate sections, unless there already is one.
        if lines[-1]:
            lines.append("")

    lines = [f'Photo Cleaner: checked {plural(photo_count, "photo")} in "{name}"']

    # Part 1: identical photos.
    lines += ["", "1. Identical photos", ""]
    if not groups:
        lines.append("Good news: no identical photos were found.")
    else:
        lines.append(f"Found {plural(len(groups), 'group')} of identical photos.")
        for number, group in enumerate(groups, start=1):
            size = human_size(os.path.getsize(group[0]))
            lines.append("")
            lines.append(f"Group {number}: {len(group)} identical copies ({size} each)")
            lines.append(f"  Keep:          {show(group[0])}")
            lines.append(f"  Extra copies:  {show(group[1])}")
            for path in group[2:]:
                lines.append(INDENT + show(path))
        duplicates_total = sum(extra_space(group) for group in groups)
        lines.append("")
        lines.append(
            f"You could free up about {human_size(duplicates_total)} by removing the extra copies."
        )

    # Pictures covered in text are listed in part 3, so part 2 leaves them out (decision #15).
    text_paths = {path for path, _ in text_heavy or ()}
    chat_pictures = [item for item in forwarded if item[0] not in text_paths]

    # Part 2: pictures from chat apps and social media.
    lines += ["", "2. Pictures from chat apps and social media", ""]
    if not chat_pictures:
        if forwarded:
            lines.append("The pictures from chat apps are all covered in text, so they are listed in part 3.")
        else:
            lines.append("Good news: no pictures from chat apps or social media were found.")
    else:
        lines.append("These were probably sent to you by other people, or saved from apps")
        lines.append("like WhatsApp or Instagram. Some may be precious family photos,")
        lines.append("so please look through them before removing any.")
        if len(chat_pictures) < len(forwarded):
            lines.append("(Ones that are mostly text are listed in part 3 instead.)")
        sections = [
            (VERY_LIKELY, "Very likely from a chat app or social media"),
            (PROBABLY, "Probably from a chat app (no camera details, and the small size chat apps send)"),
        ]
        for level, title in sections:
            items = [(path, reason) for path, item_level, reason in chat_pictures if item_level == level]
            if not items:
                continue
            size = sum(os.path.getsize(path) for path, _ in items)
            lines.append("")
            lines.append(f"{title}: {plural(len(items), 'picture')}, {human_size(size)}")
            for path, reason in items:
                line = f"  {human_size(os.path.getsize(path)):>9}  {show(path)}"
                if level == VERY_LIKELY:
                    line += f"  ({reason})"
                lines.append(line)

    # Part 3: screenshots and pictures covered in text.
    lines += ["", "3. Screenshots and pictures covered in text", ""]
    if text_heavy is None:
        lines.append("Pictures covered in text weren't checked, because a free add-on is missing.")
        lines.append("To add it, type this and press Return:")
        lines.append("  python3 -m pip install --user pyobjc-framework-Vision")

    greetings = [path for path, kind in text_heavy or () if kind == GREETING]
    documents = [path for path, kind in text_heavy or () if kind == DOCUMENT]
    sections = [
        ("Greetings, memes and quotes", greetings, {}, [
            "Pictures that are mostly words, with no camera details, so they were probably",
            "sent to you or saved from the internet. These are often the easiest to let go",
            "of, but please have a quick look first.",
        ]),
        ("Photos of documents", documents, {}, [
            "Photos you took of pages with writing on them, like bills, letters or receipts.",
            "Some may be important, so please check them before removing any.",
        ]),
        ("Screenshots", [path for path, _ in screenshots], dict(screenshots), [
            "Pictures of a phone or computer screen. Some may hold something you wanted",
            "to keep, like a ticket, a message or an address, so please look through them",
            "before removing any.",
        ]),
    ]
    if not (greetings or documents or screenshots):
        blank_line()
        if text_heavy is None:
            lines.append("Good news: no screenshots were found.")
        else:
            lines.append("Good news: no screenshots or pictures covered in text were found.")
    for title, paths, reasons, explanation in sections:
        if not paths:
            continue
        blank_line()
        size = sum(os.path.getsize(path) for path in paths)
        lines.append(f"{title}: {plural(len(paths), 'picture')}, {human_size(size)}")
        lines += explanation
        for path in paths:
            line = f"  {human_size(os.path.getsize(path)):>9}  {show(path)}"
            if path in reasons:
                line += f"  ({reasons[path]})"
            lines.append(line)

    # The grand total. A picture can be in more than one list, so we count each one only once.
    parts_with_results = sum(1 for part in (groups, forwarded, screenshots, text_heavy) if part)
    if parts_with_results >= 2:
        listed = {path for group in groups for path in group[1:]}
        listed |= {path for path, _, _ in forwarded}
        listed |= {path for path, _ in screenshots}
        listed |= text_paths
        grand_total = sum(os.path.getsize(path) for path in listed)
        lines.append("")
        lines.append(f"Altogether, you could free up about {human_size(grand_total)}.")
        lines.append("(Pictures that appear in more than one list are only counted once.)")

    lines += ["", "Nothing has been deleted. This is only a list."]
    return "\n".join(lines)
