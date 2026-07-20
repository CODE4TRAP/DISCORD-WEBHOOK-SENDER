# DISCORD WEBHOOK CONSOLE TOOL

A LIGHTWEIGHT, INTERACTIVE NODE.JS AND PYTHON CONSOLE APPLICATION TO SEND SIMPLE TEXT OR RICH EMBED MESSAGES TO DISCORD WEBHOOKS.

CREATED BY **@CODE4TRAP**

---

## 📁 FILE STRUCTURE

- `index.js`: MAIN JAVASCRIPT CONSOLE APPLICATION (NODE.JS).
- `main.py`: MAIN PYTHON CONSOLE APPLICATION (PYTHON 3).
- `config.json`: STORES YOUR DISCORD WEBHOOK URL.
- `message.json`: MESSAGE TEMPLATE CONTAINING SIMPLE TEXT AND EMBED SETTINGS.
- `package.json`: NODE.JS PROJECT MANIFEST.

---

## ⚙️ CONFIGURATION

### 1. CONFIGURE WEBHOOK URL (`config.json`)
OPEN `config.json` AND PASTE YOUR DISCORD WEBHOOK URL:
```json
{
  "webhook_url": "https://discord.com/api/webhooks/YOUR_WEBHOOK_ID/YOUR_WEBHOOK_TOKEN"
}
```

### 2. CUSTOMIZE MESSAGE TEMPLATE (`message.json`)
UPDATE `message.json` WITH YOUR DESIRED TEXT AND EMBED CONFIGURATION:
```json
{
  "simple_text": {
    "username": "TRAP </>",
    "avatar_url": "https://example.com/avatar.jpg",
    "content": "# DM ON @CODE4TRAP FOR ANY HELP !\n**> MAKE SURE TO SUBSCRIBE TRAP**"
  },
  "embed_message": {
    "username": "TRAP </>",
    "avatar_url": "https://example.com/avatar.jpg",
    "content": "",
    "title": "DM ON @CODE4TRAP FOR ANY HELP !",
    "description": "-# MAKE SURE TO SUBSCRIBE TRAP",
    "color": "#FFFFFF",
    "image_url": "https://example.com/banner.jpg",
    "thumbnail_url": "https://example.com/thumb.jpg",
    "footer": "MADE BY @CODE4TRAP",
    "footer_icon_url": "https://example.com/icon.jpg"
  }
}
```

---

## 🚀 HOW TO RUN

### USING NODE.JS (JAVASCRIPT):
```bash
node index.js
```
OR
```bash
npm start
```

### USING PYTHON:
```bash
python main.py
```

---

## 🕹️ INTERACTIVE OPTIONS

- **OPTION 1 (SIMPLE TEXT)**: SENDS PLAIN TEXT MESSAGE USING `simple_text` CONFIGURATION FROM `message.json`.
- **OPTION 2 (EMBED)**: SENDS A RICH EMBED MESSAGE USING `embed_message` CONFIGURATION FROM `message.json` (INCLUDES TITLE, DESCRIPTION, COLOR, EMBEDDED IMAGE, THUMBNAIL, AND FOOTER WITH ICON).
- **OPTION 0 (EXIT)**: EXITS THE CONSOLE CONTROL PANEL.
