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

The whole page is one image, like a card profile. `README.md` holds one `<picture>` block:

```html
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="dark_mode.svg">
  <source media="(prefers-color-scheme: light)" srcset="light_mode.svg">
  <img alt="..." src="dark_mode.svg">
</picture>
```

GitHub picks the light or the dark file from the reader's theme.

| File | Job |
|------|-----|
| `light_mode.svg` | Card for light mode |
| `dark_mode.svg` | Card for dark mode |
| `README.md` | Shows the card image |

Each card has two parts:
- **Left:** the portrait, drawn with ASCII characters, 46 columns by 47 rows.
- **Right:** a terminal-style list: system, skills, contact, GitHub numbers.

---

## 🎨 Customize

### Change the text
The text on the right side is inside the SVG files. Open `light_mode.svg` in a text editor and change the text between `<tspan class="value">` and `</tspan>`. Make the same change in `dark_mode.svg`.

The dotted leaders (`...`) keep the value column aligned. If a key gets longer, remove some dots.

### Change the portrait
The portrait is made from your own photo and lives in `.freebuff/card/art.txt`. The file has 60 columns. To change the picture:
1. Pick an image with a light background.
2. Convert it to ASCII text with any ASCII art tool.
3. Put the result in `art.txt`.
4. Run `node .freebuff/card/build.mjs` to rebuild both cards.

The `.freebuff` folder is on your computer only and is not in the GitHub repository. The built cards (`light_mode.svg` and `dark_mode.svg`) are in the repository.

### Change the colors
The colors are in `.freebuff/card/build.mjs`:
- `bg` is the card background.
- `t` is the main text, `key` the keys, `value` the values, `cc` the dots.
- `art` is the portrait color.

Run `node .freebuff/card/build.mjs` after a change.

### Change the link
The link of the whole card is in `README.md`. Change the `href` value.

---

## 🐛 Troubleshooting

### The card does not show
1. Make sure `light_mode.svg` and `dark_mode.svg` are in the repository root.
2. Check the file names in `README.md`.
3. Reload the page with `Ctrl+F5`.

### The text looks shifted
The card uses the system monospace font (`ui-monospace`, `Consolas`, `Menlo`). If the browser has no monospace font, the columns move a little.

### The portrait looks broken
Each line of `art.txt` must be 60 characters wide. Pad short lines with spaces.

---

## 📚 Links

- [Awesome GitHub Profile README](https://github.com/abhisheknaiidu/awesome-github-profile-readme)
- [GitHub Docs: Managing your profile README](https://docs.github.com/en/account-and-profile/setting-up-and-managing-your-github-profile/customizing-your-profile/managing-your-profile-readme)

---

**Made with ❤️ by Maryam Azadmehr**
