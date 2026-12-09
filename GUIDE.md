# 🎨 Profile guide

This guide shows how to publish this profile on GitHub and how to change each part of it.

---

## 📋 Setup

### Step 1: Create the repository
1. Sign in to GitHub.
2. Create a new repository with **exactly your username**.
   - If your username is `MaryamAzadmehr`, the repository name must be `MaryamAzadmehr`.
3. Set the repository to **Public**.
4. Do **not** turn on "Add a README file" (the README already exists).

### Step 2: Upload the files
```bash
cd C:\Users\Mimi\Desktop\MaryamAzadmehr

git init
git add .
git commit -m "✨ Profile README"
git branch -M main
git remote add origin https://github.com/MaryamAzadmehr/MaryamAzadmehr.git
git push -u origin main
```

### Step 3: Check the result
Open `https://github.com/MaryamAzadmehr`. You see the profile card.

---

## 🧱 Structure

`README.md` shows two pictures:

1. **The profile card** (`dark_mode.svg` / `light_mode.svg`). GitHub picks the dark or the light card from the reader's theme. A click on the card opens LinkedIn.
2. **The 3D contribution graph** (`profile-3d-contrib/`), redrawn every hour by `.github/workflows/3d-contrib.yml`.

The card has two parts:
- **Left:** a portrait drawn with characters (64 columns by 58 rows), made from `card/photo.jpg`.
- **Right:** a terminal-style list: about, languages, focus, contact, GitHub stats.

| File | Job |
|------|-----|
| `card/generate.py` | Draws both cards. The text of the card is at the top of this file. |
| `card/art.txt` | The portrait |
| `card/make_ascii.py` | Makes `card/art.txt` from a photo |
| `card/stats.json` | The last GitHub numbers |
| `card/font.woff2` | JetBrains Mono, put inside the cards so every column lines up |
| `.github/workflows/profile-card.yml` | Draws the card again every day, and on every push that changes `card/generate.py` or `card/art.txt` |

The GitHub stats (repos, stars, followers, following, commits, contributions) and the uptime are updated every day by the workflow. To update them now: **Actions → Profile card → Run workflow**.

---

## 🎨 Customize

You need Python 3. All commands run in the repository folder.

### Change the text
1. Open `card/generate.py`.
2. Change the lists `ABOUT` (about, languages, focus) and `CONTACT`. `None` makes an empty `.` line.
3. Run:
   ```bash
   python3 card/generate.py --offline
   ```
4. Commit and push `card/generate.py`, `dark_mode.svg` and `light_mode.svg`.

The dots fill each line by themselves. Keep a line under 64 characters.

### Change the portrait
```bash
pip install pillow numpy
python3 card/make_ascii.py card/photo.jpg --mask card/mask.png --box 5,35,250,393
python3 card/generate.py --offline
```
- `--box` is the part of the photo to use: left, top, right, bottom, in pixels.
- `--mask` is a black-and-white copy of the photo: white is the person, black is the background. For a new photo, make a new mask (for example with a background remover) or leave `--mask` out.

### Change the colors
The colors are in `THEMES` in `card/generate.py`: `bg` background, `art` portrait, `key` keys, `value` values, `cc` dots, `accent` name and section marks. Then run `python3 card/generate.py --offline`.

### Change the link
The link of the card is the `href` in `README.md`.

---

## 🐛 Troubleshooting

### The card does not show
1. Make sure `light_mode.svg` and `dark_mode.svg` are in the repository root.
2. Reload the page with `Ctrl+F5`.

### The numbers do not change
Open **Actions → Profile card** and look at the last run. Run it by hand with **Run workflow**.

### The text looks shifted
The font is inside the card, so this should not happen on GitHub. If you changed the text, check that no line is longer than 64 characters.

---

## 📚 Links

- [Awesome GitHub Profile README](https://github.com/abhisheknaiidu/awesome-github-profile-readme)
- [GitHub Docs: Managing your profile README](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme)

---

**Made with ❤️ by Maryam Azadmehr**
