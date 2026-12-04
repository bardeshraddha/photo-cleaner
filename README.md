# Photo Cleaner

Photo Cleaner looks through a folder of photos and lists clutter that is
taking up space:

1. **Identical photos:** the same photo saved more than once, even with a different name.
2. **Pictures from chat apps and social media:** pictures that were probably sent
   to you on apps like WhatsApp, or saved from apps like Instagram.
3. **Screenshots and pictures covered in text:** screenshots, "Good morning" greetings,
   memes and quotes, and photos you took of bills, letters or receipts.

It tells you how much space you could free up.

**Photo Cleaner never deletes anything.** It only gives you a list.
You decide what to keep and what to remove.

## What you need

- A Mac. Photo Cleaner uses the Python that comes built in.
- Two free add-ons. You only need to install them once. Open the **Terminal** app,
  then type each line below and press Return:
  ```
  python3 -m pip install --user Pillow
  python3 -m pip install --user pyobjc-framework-Vision
  ```
  - **Pillow** lets Photo Cleaner look inside pictures.
  - **pyobjc-framework-Vision** lets Photo Cleaner use the Mac's built-in text finder
    to spot pictures covered in text.

  If you forget, Photo Cleaner will remind you.

## How to use it

1. Open the **Terminal** app (search for "Terminal" with Spotlight: press ⌘ + Space).
2. Go to the Photo Cleaner folder by typing this and pressing Return:
   ```
   cd ~/photo-cleaner
   ```
3. Type the command below, then a space. Don't press Return yet:
   ```
   python3 -m photo_cleaner
   ```
4. Drag the folder of photos you want to check into the Terminal window.
   Its location will appear after the command. Now press Return.

Large folders can take a few minutes. Photo Cleaner shows how far along it is.

## What you'll see

*This is an example. Your numbers and file names will be different.*

```
Checking your photos. Large folders can take a few minutes...
  Looked for text in 100 of 1,240 pictures...
  ...

Photo Cleaner: checked 1,240 photos in "Phone Backup"

1. Identical photos

Found 3 groups of identical photos.

Group 1: 3 identical copies (2.1 MB each)
  Keep:          Phone Backup/2023/IMG_0012.jpg
  Extra copies:  Phone Backup/WhatsApp/IMG-20230101-WA0004.jpg
                 Phone Backup/Downloads/IMG_0012 (1).jpg
...

You could free up about 14.6 MB by removing the extra copies.

2. Pictures from chat apps and social media

These were probably sent to you by other people, or saved from apps
like WhatsApp or Instagram. Some may be precious family photos,
so please look through them before removing any.
(Ones that are mostly text are listed in part 3 instead.)

Very likely from a chat app or social media: 2 pictures, 410.4 KB
   230.2 KB  Phone Backup/WhatsApp/IMG-20230105-WA0011.jpg  (the name looks like a WhatsApp picture)
   180.2 KB  Phone Backup/PHOTO-2023-02-14-18-30-05.jpg  (the name looks like a WhatsApp picture)
...

3. Screenshots and pictures covered in text

Greetings, memes and quotes: 12 pictures, 1.6 MB
Pictures that are mostly words, with no camera details, so they were probably
sent to you or saved from the internet. These are often the easiest to let go
of, but please have a quick look first.
   210.5 KB  Phone Backup/WhatsApp/IMG-20231112-WA0002.jpg
   130.2 KB  Phone Backup/Downloads/good_morning.jpg
...

Photos of documents: 3 pictures, 7.9 MB
Photos you took of pages with writing on them, like bills, letters or receipts.
Some may be important, so please check them before removing any.
     2.8 MB  Phone Backup/2023/IMG_0187.HEIC
...

Screenshots: 25 pictures, 18.3 MB
Pictures of a phone or computer screen. Some may hold something you wanted
to keep, like a ticket, a message or an address, so please look through them
before removing any.
     1.9 MB  Phone Backup/2024/IMG_0420.PNG  (it is labelled as a screenshot)
...

Altogether, you could free up about 42.8 MB.
(Pictures that appear in more than one list are only counted once.)

Nothing has been deleted. This is only a list.
```

**Identical photos**
- **Keep** is the oldest copy, which is most likely the original.
- **Extra copies** are files that are exactly the same, even if their names are different.
- The groups that free up the most space are shown first.

**Pictures from chat apps**
- **Very likely** means the name, folder or hidden label points to a chat or social media app.
- **Probably** means the picture has no camera details and is the small size chat apps send.
- Pictures from chat apps that are mostly words are listed in part 3, with the greetings.
  What's left in part 2 may include family photos someone sent you, so please look
  before removing anything.

**Screenshots and pictures covered in text**
- **Greetings, memes and quotes** are pictures mostly covered in words that you didn't
  take yourself: they have no camera details.
- **Photos of documents** are pictures mostly covered in words that you *did* take
  with your camera, like a photo of a bill or a letter.
- **Screenshots** are pictures of a phone or computer screen. They're spotted by their
  name, a hidden "Screenshot" label, or the exact size of an iPhone or iPad screen.
- A document someone *sent* you on WhatsApp has no camera details, so it will be listed
  with the greetings. Please have a quick look before removing anything.

**Good to know**
- Files are only ever read, never changed, moved or deleted.
- Looking for text is the slow part of the check. Everything happens on your Mac,
  and nothing is uploaded anywhere.
- Photo Cleaner only notes *where* there is text in a picture. It never saves or shows
  what the text says.
- Photo Cleaner doesn't look inside the Mac **Photos** app library. The Photos app
  looks after its own pictures, and changing files inside it can damage it.
- To stop a check part-way through, press **Control + C**. Nothing will have been changed.

## Where this is heading

This version is for testing, not for everyday users: it needs the Terminal and two add-ons.

This Mac version is a prototype, built to prove that finding duplicate,
forwarded and text-heavy photos really works. The goal is a phone app for
elderly users that does the same job right on their phone. Photos will be
checked on the phone itself, so they never leave it and are never uploaded
anywhere.

## For developers

Run the automatic checks from the `photo-cleaner` folder:
```
python3 -m unittest discover tests
```
Important decisions, and the reasons for them, are recorded in
[`docs/decisions.md`](docs/decisions.md).
