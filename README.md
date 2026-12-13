# iMessage Wrapped

by Brian Lee

This turns your Messages history into a Spotify Wrapped-style story: a web page you tap through, plus 15 images sized for an Instagram story.

Everything runs on your own Mac. Nothing is uploaded anywhere.

**You need:**
- A Mac that has your iMessages on it (Messages signed in, synced with iCloud)
- About 10 minutes
- Google Chrome (only for making the Instagram images)

You'll add two files of your own to the project folder:

| File | What it is |
|---|---|
| `chat.db` | your Messages history |
| `contacts.vcf` | your contacts, so names show instead of phone numbers |

## Get the code

On this page, click **Code › Download ZIP**, then unzip it (it unzips as `imessage-wrapped-main`). Put the folder somewhere easy, like Documents. Or, if you use git:

```
git clone https://github.com/lee1903/imessage-wrapped.git
```

## Step 1: Copy your Messages file (chat.db) into the folder

1. Quit the Messages app (**Cmd+Q**). This makes sure your latest messages are saved into the file.
2. In Finder, choose **Go › Go to Folder…** from the menu bar (or press **Shift+Cmd+G**).
3. Paste this and press Return:
   ```
   ~/Library/Messages
   ```
4. Find the file named `chat.db`.
5. Hold the **Option** key and drag `chat.db` into the project folder. Holding Option makes a **copy**. Don't move the original: Messages needs it.

Check that the copied file is named exactly `chat.db` (not "chat copy.db").

> **Can't see the Library folder or chat.db?** Make sure you pasted the path exactly, including the `~` at the start.

## Step 2: Export your contacts (contacts.vcf) into the folder

1. Open the Contacts app.
2. Click **All Contacts** in the sidebar. (No sidebar? Choose **View › Show Groups**.)
3. Click any contact, then press **Cmd+A** to select everyone.
4. Choose **File › Export › Export vCard…**
5. Save it into the project folder and name it `contacts.vcf`.

You can skip this step. If you do, people show up as phone numbers.

Your folder should now contain `chat.db` and `contacts.vcf` alongside the scripts.

## Step 3: Open Terminal in the folder

1. Open Terminal (**Applications › Utilities › Terminal**, or press **Cmd+Space** and type Terminal).
2. Type `cd ` (with a space after it), drag the project folder from Finder into the Terminal window, and press Return.

## Step 4: Build your Wrapped

Paste:

```
python3 wrapped.py
```

It finds `chat.db` and `contacts.vcf` in the folder on its own and takes a few seconds. The first line it prints should say something like `contacts: 1061 phone/email keys`. If it says `no contacts.vcf found`, the contacts file isn't in the folder or has a different name.

> **A pop-up asks you to install "command line developer tools"?** Click Install and let it finish, then run the command again. Your Mac needs this once to run Python.

When it finishes, open the page:

```
open wrapped_2026.html
```

Tap the right side of the slide (or press the right arrow key) to go forward, and the left side to go back. The **Data** button shows every stat as a table.

---

## 🎉 You're done!!!!!

---

## Step 5 (optional): Make the Instagram story images

This needs Google Chrome installed in your Applications folder.

Install the one image library it uses (one time only):

```
pip3 install pillow
```

> **Error saying "externally-managed-environment"?** Use this instead:
> ```
> python3 -m pip install --user --break-system-packages pillow
> ```

Then:

```
python3 export.py
```

This creates a `story` folder with 15 images, `01.png` to `15.png`, each at 1080×1920, ready to post. Each slide sits on a blurred background in its own colors. The plain full-screen versions are in `story/flat/`.

AirDrop the ones you want to your phone and post them.

**Extra options:**

| Command | What it does |
|---|---|
| `python3 export.py --slides 1,2,9` | only make some slides |
| `python3 export.py --card 0.88` | make the slide card bigger |
| `python3 export.py --blur 90` | make the background blurrier |

## What the stats mean

- Tapbacks (hearts, haha, etc.) don't count as messages.
- **Top people** only counts one-on-one chats. Group chats are ranked separately.
- **Reply time** is the typical (median) gap before someone answers in a one-on-one chat. Gaps over 12 hours count as a new conversation, not a slow reply.
- **Left on read:** you read their last message and sent nothing back, not even a tapback, for at least a day.
- **Haha awards** count haha tapbacks and 😂/🤣 reactions, minus any you took back. "Funniest" = whose messages you laughed at most. "Biggest fans" = who laughed at yours most. Group chats are included.
- **Latest-night texter** = most messages sent to you between midnight and 5am.

By default it covers this year. For a different year:

```
python3 wrapped.py --year 2025
```

(The page and image file names stay "2026" but show the right year inside.)
