# Decision Log

A record of the important choices made in this project and why we made them.
New decisions go at the bottom.

Each entry has:
- **Date:** when the decision was made
- **Decision:** what we decided
- **Why:** the reason
- **Alternatives considered:** other options, and why we didn't pick them
- **Revisit when:** what would make us think again

---

## 1. Never delete files, only list them

- **Date:** 23 Oct 2026
- **Decision:** The tool only lists photos that could be removed and how much space that
  would free. It never deletes, moves, renames or changes any file. The person decides
  what to do.
- **Why:** Our users are elderly. Losing a precious photo by mistake would be far worse
  than keeping a few extra copies. A list is always safe, and it builds trust.
- **Alternatives considered:**
  - *Delete automatically:* fastest, but one mistake could lose a photo forever.
  - *Delete after the person confirms:* still risky. People often tap "Yes" without reading.
  - *Move extra copies to a "review" folder:* safer, but files still get moved around, which
    can confuse people and break albums.
- **Revisit when:** users clearly trust the results and ask for help removing photos. Even then,
  use the phone's own "Recently Deleted" bin so anything can be recovered.

## 2. On-device processing by default, no uploading photos

- **Date:** 23 Oct 2026
- **Decision:** Photos are checked on the person's own device. They are never uploaded to
  the internet or sent to an online service.
- **Why:** Photos are deeply personal. Keeping them on the device protects privacy, works
  without an internet connection, and is easy to explain to users and their families:
  "your photos never leave your phone."
- **Alternatives considered:**
  - *Online (cloud) processing:* more computing power for harder tasks such as reading text
    in photos, but it means uploading private photos, needs an internet connection, and
    costs money to run.
- **Revisit when:** a feature truly can't run well on a phone. Even then, it should be optional,
  clearly explained, and switched off unless the person turns it on.

## 3. Build a Mac prototype first, phone app later

- **Date:** 23 Oct 2026
- **Decision:** Build a small Python tool on a Mac to prove that detecting duplicates,
  forwarded images and text-heavy photos actually works. The final product is a phone
  app for elderly users.
- **Why:** Testing ideas on a Mac is much quicker and cheaper than building a phone app.
  We learn which detection methods work before spending time on screens and app stores.
- **Alternatives considered:**
  - *Build the phone app straight away:* we'd get to the real product sooner, but every
    change would be slower, and we might build screens for detection that doesn't work.
- **Revisit when:** all three kinds of detection work well on the Mac, or a detection method
  turns out to be impossible on a phone.

## 4. Start with exact duplicates, even though the iPhone already finds them

- **Date:** 24 Oct 2026
- **Decision:** Milestone 1 finds exact duplicate photos, even though the iPhone's Photos app
  already has a "Duplicates" feature.
- **Why:** It's the simplest useful step. It sets up the project's foundations (finding photos,
  friendly reports, automatic checks, the never-delete rule) without needing any add-ons.
  The real value of this product is in the later milestones, forwarded images and
  text-heavy photos, which the iPhone doesn't offer.
- **Alternatives considered:**
  - *Start with forwarded images or text-heavy photos:* more valuable to users, but harder,
    and they need extra add-ons, so there's more to go wrong on day one.
  - *Skip duplicates entirely:* saves time, but we'd lose a simple, reliable first step
    to build on.
- **Revisit when:** planning the phone app. Duplicates may not need to be a main feature there,
  since the iPhone already handles it. It could become a small extra, or be left out.

## 5. When copies have the same date, keep the one with the "original" name

- **Date:** 18 Nov 2026
- **Decision:** We still suggest keeping the oldest copy. But when copies have exactly the
  same date, we prefer the one whose name doesn't look like a copy (such as "copy",
  "copy 2", "(1)" or "Copy of ..."). If that still doesn't decide it, we prefer the
  shorter name.
- **Why:** Testing on a real folder (the Maui photoshoot) suggested keeping
  "shraddha 3 copy.jpg" and removing "shraddha 3.jpg". Both had the same date, so the
  tool fell back to alphabetical order, which put the "copy" first. That looks backwards
  and could confuse or worry our users.
- **Alternatives considered:**
  - *Alphabetical order only (what we had):* simple, but it gave the confusing result above.
  - *Decide by name only, ignoring dates:* a renamed original (like "Grandma's birthday.jpg")
    could lose to a newer copy with a plainer name. The date is a stronger clue.
  - *Also treat names ending in "-1" as copies:* rejected, because ordinary names like
    "Holiday-2023.jpg" would be mistaken for copies.
- **Revisit when:** we see other copy-naming patterns in real folders (for example from
  Google downloads, WhatsApp or phones), or when building the phone app, where the
  phone's photo library gives its own dates.

## 6. Spot forwarded pictures mainly by missing camera details and small size

- **Date:** 18 Nov 2026
- **Decision:** A picture is "probably from a chat app" when it has no camera details
  (no camera make or model, no date taken) *and* its longest side is 1,600 pixels or less.
  It is "very likely" when its name, its folder, or its hidden "made by" label points to
  a chat or social media app (for example "IMG-…-WA0004.jpg", a "WhatsApp Images" folder,
  or "Instagram").
- **Why:** Chat apps remove camera details and shrink pictures when sending. On an iPhone,
  saved pictures get ordinary names like "IMG_1234.JPG", so names alone won't work in the
  phone app, but missing camera details will. Both clues are needed together: the Maui
  photoshoot photos had no camera details either, but they are far too big to be from a chat app.
- **Alternatives considered:**
  - *File names only:* very reliable when present, but they disappear on an iPhone.
  - *Missing camera details only:* would wrongly flag all 176 Maui photos.
  - *Treat the "Picasa" label as a WhatsApp clue:* seen on a real WhatsApp picture, but not
    confirmed, and real Picasa users could have it on their own photos. Left out for now.
- **Revisit when:** we have a real WhatsApp "HD" picture (up to 4,096 pixels, which the size
  rule won't catch), or we find pictures the rules get wrong.

## 7. Skip HEIC and PNG files when looking for forwarded pictures

- **Date:** 18 Nov 2026
- **Decision:** The chat-app check only looks at JPG and WebP pictures.
- **Why:** HEIC is the iPhone camera's own format, and chat apps convert pictures to JPG before
  sending, so HEIC files are almost always the person's own photos. PNG files are mostly
  screenshots, which belong to Milestone 3. This also avoids a second add-on for reading HEIC.
- **Alternatives considered:**
  - *Check every kind of picture:* more complete, but screenshots would flood the list, and
    reading HEIC needs another add-on.
- **Revisit when:** building Milestone 3 (decide where screenshots belong), or if we find chat
  apps that send HEIC or PNG.

## 8. List all chat-app pictures, with a gentle warning

- **Date:** 18 Nov 2026
- **Decision:** The report lists every picture that seems to come from a chat app or social
  media, with the reason for each, and warns that some may be precious family photos.
- **Why:** The tool can't tell a forwarded "Good morning" greeting from a grandchild's photo sent
  on WhatsApp. Our real test proved it: a family photo and an Instagram picture looked almost
  the same to the tool. Showing everything with a clear warning keeps the person in charge.
- **Alternatives considered:**
  - *Wait for Milestone 3 and list only text-heavy pictures:* safer, but misses forwarded
    clutter that has no text.
  - *Leave out "probably" pictures:* fewer mistakes, but would also miss family-sized clutter.
- **Revisit when:** Milestone 3 can spot greetings and memes. Then those could be shown
  separately from pictures that might be family photos.

## 9. Skip the Mac Photos Library when checking a folder

- **Date:** 18 Nov 2026
- **Decision:** When checking a folder, the tool doesn't go inside any Photos app library
  (folders ending in ".photoslibrary"). Pointing the tool directly at the library's
  "originals" folder still works.
- **Why:** Checking the whole Pictures folder flagged 2,416 pictures as "from chat apps". All
  of them were the Photos app's own small preview copies inside its library. They aren't real
  photos, and people shouldn't be encouraged to touch files inside the library, which can
  damage it.
- **Alternatives considered:**
  - *Check the library's "originals" folder automatically:* useful, but most originals may be
    in iCloud anyway, and the Photos app is better at managing its own photos.
- **Revisit when:** building the phone app, which will read the phone's photo library through
  the phone's own tools rather than as files.

## 10. Focus Milestone 3 on greetings and memes, not screenshots and documents

- **Date:** 3 Dec 2026
- **Decision:** Milestone 3 mainly looks for forwarded greetings, memes and other pictures
  covered in text. Screenshots and photos of documents are still listed with their sizes,
  but they are a smaller part.
- **Why:** The iPhone's Photos app already sorts many of these pictures into groups, using
  Apple's built-in text finder. On our test iPhone, Collections → Utilities shows Receipts,
  Handwriting, Illustrations, QR Codes, Documents, Recently Saved and others, and Screenshots
  has its own group under Media Types. "Illustrations" and "Recently Saved" may catch some
  greetings, but not photo-style greetings (a sunrise with "Good Morning" written on it) or
  older forwards. None of these groups say how much space they take up.
- **Alternatives considered:**
  - *Treat all text-heavy pictures equally:* simpler, but much of the effort would repeat what
    the iPhone already does.
  - *Skip screenshots and documents entirely:* less work, but people would lose a useful
    "how much space" total, and these are easy to list once text-finding works.
- **Revisit when:** planning the phone app (check which groups the Photos app has by then), or
  if Apple adds its own group for greetings and memes.

## 11. Use Apple's built-in text finder instead of Tesseract

- **Date:** 3 Dec 2026
- **Decision:** To spot text in pictures, use Apple's built-in text finder (called "Vision"),
  in its "find text" mode. It marks *where* text is in a picture without reading the words.
  On the Mac, Python talks to it through a free add-on (`pyobjc-framework-Vision`).
- **Why:** The phone app is meant for iPhone, which has the same text finder built in, so the
  prototype tests exactly what the app will use. It works well on everyday pictures such as
  greetings, memes and screenshots. It finds text in any language or script, including Hindi,
  with no extra files. And because it never reads the words, nothing private (like bank
  details on a bill) passes through the tool.
- **Alternatives considered:**
  - *Tesseract (what we first planned):* free and open source, and works on Android too.
    But it needs Homebrew to install on this Mac, plus a separate file for each language. It
    was built for clean scanned pages and often struggles with text over photos or fancy fonts.
  - *Apple's "read text" mode:* reads the actual words, which we don't need, and only works in
    the languages Apple supports.
- **Revisit when:** an Android version is planned (Android would use Google's own on-phone
  tool, called ML Kit), or "find text" mode turns out to miss too much in testing.

## 12. Spot screenshots by their name, or by the exact size of an iPhone or iPad screen

- **Date:** 4 Dec 2026
- **Decision:** Screenshots are part of Milestone 3. A picture is a screenshot if its name says
  so ("Screenshot…", "Screen Shot…"), or if it's a PNG with no camera details that is exactly
  the size of an iPhone or iPad screen. They are listed with a gentle warning, because they
  often hold something the person meant to keep, like a ticket or an address.
- **Why:** Decision #7 left screenshots for this milestone. These clues are quick, because the
  tool doesn't need to look at what the picture shows. iPhone screenshots are always PNG files
  of the screen's exact size, even after copying to a computer gives them a plain name like
  "IMG_1234.PNG".
- **Alternatives considered:**
  - *Treat every PNG without camera details as a screenshot:* simpler, but would also catch logos,
    drawings and stickers saved from the internet.
  - *Also list Mac screen sizes:* Macs come in too many screen sizes, and Mac screenshots are
    always named "Screenshot…" anyway.
- **Revisit when:** Apple releases an iPhone or iPad with a new screen size (add it to the list),
  or when building the phone app, where the Photos library marks screenshots itself.

## 13. Check for text in two steps: a quick look, then a careful second look

- **Date:** 4 Dec 2026
- **Decision:** Every picture first gets Apple's quick "find text" check. Only pictures where it
  finds a fair amount of text (to start with, more than about 2% of the picture) get a second,
  careful look with Apple's "read text" mode. The second look decides how much of the
  picture is really text. The tool only keeps *where* the text is. The words themselves are
  thrown away straight away, never saved and never shown. This updates decision #11.
- **Why:** On 179 real photos in the Pictures folder, the quick check mistook beach scenes for
  text: a family on the sand (7.7%), leaves and rocks (about 3%). That scored higher than our
  practice Hindi greeting (6%), so no single cut-off could tell them apart. The careful look
  scored all those beach photos 0% but still confirmed both practice greetings, English (18%)
  and Hindi (8%). Because only a few pictures need the second look (4 of 179 here), the whole
  check stays fast.
- **Alternatives considered:**
  - *Quick check only (decision #11):* fastest and never reads words, but it flags ordinary
    family photos, which would worry our users.
  - *Careful look on every picture:* just as accurate, but 5–10 times slower on big folders.
  - *A higher cut-off for the quick check:* would hide the false matches, but also some real
    greetings, like the practice Hindi one.
- **Revisit when:** we test on real greetings, especially Hindi and other Indian languages. The
  careful look doesn't support those languages, and so far it has only seen one practice
  picture that we drew. Also revisit if the second look turns out to be too slow on large folders.

## 14. Call a picture "covered in text" at 5%, and sort it by its camera details

- **Date:** 4 Dec 2026
- **Decision:** After the two-step check (decision #13), a picture counts as "covered in text"
  if text covers at least 5% of it. If it has camera details, or is a HEIC file, the person
  took it, so it's listed as a *photo of a document*. Without camera details, it's listed as a
  *greeting, meme or quote*. Screenshots are already listed, so they aren't checked again.
- **Why:** In our tests, all 179 real photos scored under 2%. The practice greetings and meme
  scored 8–18%, the real Instagram quote 24%, and the practice bill 35%. 5% sits in the gap,
  with room on both sides. Camera details are the same clue Milestone 2 uses, and they also
  work on an iPhone, where file names don't help.
- **Alternatives considered:**
  - *A higher cut-off, like 10%:* fewer mistakes, but would miss the practice Hindi greeting (8%).
  - *Read the words to tell greetings from documents* (e.g. "Good morning"): the careful
    reader doesn't support Hindi, and we promised not to read the words.
  - *One list for all text pictures:* simpler, but mixes important bills with throwaway greetings.
- **Revisit when:** we test on real greetings (so far the cut-off is based on practice pictures
  we drew). Also watch for documents *sent* through WhatsApp (such as a bill from a relative):
  they have no camera details, so they will be listed as greetings.

## 15. List chat-app pictures covered in text with greetings, not with possible family photos

- **Date:** 4 Dec 2026
- **Decision:** Chat-app pictures that are covered in text move from part 2 of the report to
  "Greetings, memes and quotes" in part 3. Part 2 keeps the rest: chat-app pictures that may be
  family photos, with their gentle warning. Each picture is listed only once.
- **Why:** Decision #8 said to do this once greetings and memes could be spotted. Greetings are
  usually the easiest pictures to let go of. Keeping them apart from possible family photos makes
  part 2 shorter, so its warning means more.
- **Alternatives considered:**
  - *List them in both parts:* confusing, and the same picture would appear twice.
  - *Keep part 2 as it was and add a label to each picture:* longer lists that are harder to read.
- **Revisit when:** we test on a real WhatsApp folder.

## 16. Fixes after the first test on real WhatsApp pictures and screenshots

- **Date:** 4 Dec 2026
- **Decision:** Three changes:
  1. **Screenshots:** use the hidden "Screenshot" label that iPhones write into every
     screenshot as a clue. For the size rule, only a camera make or model counts as camera
     details, not the "date taken".
  2. **Cut-off:** a picture is "covered in text" from **4%**, not 5% (this updates decision #14).
  3. **WhatsApp names:** pictures named like "PHOTO-2026-10-15-08-07-53.jpg" are very likely
     from WhatsApp.
- **Why:** A test folder of real pictures, saved on the iPhone and AirDropped to the Mac, showed:
  1. A real iPhone screenshot has a "date taken" and a "Screenshot" label, but no camera make
     or model. Our size rule treated the date as a camera detail, so a screenshot with a plain
     name like "IMG_1234.PNG" would have been missed.
  2. An ornate Diwali greeting, mostly artwork with a few words, scored 5.1%, only just above
     the old cut-off. Real photos scored under 2%, so 4% still leaves a clear gap.
  3. WhatsApp on the iPhone gives saved pictures this name, and the name travels with the
     picture when it's AirDropped. This also means file names may help in the phone app,
     which decision #6 assumed they wouldn't.
- **Alternatives considered:**
  - *Ignore the date for all camera-details checks:* forwarded pictures have no date, so it
    wouldn't change much, but it's a bigger change than this test justifies.
  - *Keep 5%:* fewer chances of a mistake, but greetings that are mostly artwork would be
    right on the edge.
  - *A lower cut-off, like 3%:* more room for greetings, but too close to ordinary photos.
- **Revisit when:** we test more real greetings (still only five so far), or when building the
  phone app, where the Photos library marks screenshots and keeps original file names itself.
