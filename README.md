# Photo Cleaner

Photo Cleaner looks through a folder of photos and lists clutter that is
taking up space:

1. **Identical photos:** the same photo saved more than once, even with a different name.
2. **Pictures from chat apps and social media:** pictures that were probably sent
   to you on apps like WhatsApp, or saved from apps like Instagram.

It tells you how much space you could free up.

**Photo Cleaner never deletes anything.** It only gives you a list.
You decide what to keep and what to remove.

## What you need

- A Mac. Photo Cleaner uses the Python that comes built in.
- A free add-on called **Pillow**, which lets Photo Cleaner look inside pictures.
  You only need to install it once. Open the **Terminal** app, type this and press Return:
  ```
  python3 -m pip install --user Pillow
  ```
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

Large folders can take a few minutes.

## What you'll see

*This is an example. Your numbers and file names will be different.*

```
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

Very likely from a chat app or social media: 2 pictures, 310.4 KB
   180.2 KB  Phone Backup/WhatsApp/IMG-20230105-WA0011.jpg  (the name looks like a WhatsApp picture)
   130.2 KB  Phone Backup/Downloads/good_morning.jpg  (it was saved by Instagram)
...

Altogether, you could free up about 15.2 MB.
(Pictures that appear in both lists are only counted once.)

Nothing has been deleted. This is only a list.
```

**Identical photos**
- **Keep** is the oldest copy, which is most likely the original.
- **Extra copies** are files that are exactly the same, even if their names are different.
- The groups that free up the most space are shown first.

**Pictures from chat apps**
- **Very likely** means the name, folder or hidden label points to a chat or social media app.
- **Probably** means the picture has no camera details and is the small size chat apps send.
- Photo Cleaner can't tell a forwarded greeting from a family photo someone sent you,
  so please look before removing anything.

**Good to know**
- Files are only ever read, never changed, moved or deleted.
- Photo Cleaner doesn't look inside the Mac **Photos** app library. The Photos app
  looks after its own pictures, and changing files inside it can damage it.
- To stop a check part-way through, press **Control + C**. Nothing will have been changed.

## Coming later

- Spotting **text-heavy photos**, such as screenshots and photos of documents.

## Where this is heading

This version is for testing, not for everyday users: it needs the Terminal and a small add-on.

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
