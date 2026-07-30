# DISCORD WEBHOOK CONSOLE TOOL

A LIGHTWEIGHT, INTERACTIVE NODE.JS AND PYTHON CONSOLE APPLICATION TO SEND SIMPLE TEXT, RICH EMBED, OR COMPONENTS V2 MESSAGES TO DISCORD WEBHOOKS.

CREATED BY **@CODE4TRAP**

---

## 📁 FILE STRUCTURE

- `index.js`: MAIN JAVASCRIPT CONSOLE APPLICATION (NODE.JS).
- `main.py`: MAIN PYTHON CONSOLE APPLICATION (PYTHON 3).
- `config.json`: STORES YOUR DISCORD WEBHOOK URL.
- `message.json`: MESSAGE TEMPLATE CONTAINING SIMPLE TEXT, EMBED, AND COMPONENTS V2 SETTINGS.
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
UPDATE `message.json` WITH YOUR DESIRED TEXT, EMBED, OR COMPONENTS V2 CONFIGURATION.

MULTIPLE IMAGES ARE SUPPORTED AS AN ARRAY OR AS SPACE/NEWLINE SEPARATED URLS:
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
    "title": "DM ON @CODE4TRAP FOR ANY HELP !",
    "description": "-# MAKE SURE TO SUBSCRIBE TRAP",
    "color": "#FFFFFF",
    "image_url": [
      "https://example.com/banner1.jpg",
      "https://example.com/banner2.jpg"
    ],
    "thumbnail_url": "https://example.com/thumb.jpg",
    "footer": "MADE BY @CODE4TRAP"
  },
  "components_v2": {
    "username": "GᴇɴZ Dᴇᴠᴇʟᴏᴘᴍᴇɴᴛ",
    "avatar_url": "https://example.com/avatar.jpg",
    "title": "**BOOSTERS & PREMIUM ACCESS**",
    "description": "-# ʙᴏᴏꜱᴛ ᴛʜᴇ ꜱᴇʀᴠᴇʀ 2x ᴛᴏ ᴜɴʟᴏᴄᴋ ᴇxᴄʟᴜꜱɪᴠᴇ ʙᴏᴏꜱᴛᴇʀ ᴀᴄᴄᴇꜱꜱ.\n\n> ACCESS RULES:\n\n-# ʀᴇQᴜɪʀᴇᴍᴇɴᴛ: ᴍɪɴɪᴍᴜᴍ 2x ꜱᴇʀᴠᴇʀ ʙᴏᴏꜱᴛꜱ ʀᴇQᴜɪʀᴇᴅ.",
    "color": "#FFFFFF",
    "image_url": [
      "https://example.com/image1.png",
      "https://example.com/image2.png"
    ],
    "footer": "GᴇɴZ Dᴇᴠᴇʟᴏᴘᴍᴇɴᴛ ON TOP"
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
- **OPTION 2 (EMBED)**: SENDS A RICH EMBED MESSAGE USING `embed_message` CONFIGURATION FROM `message.json` (SUPPORTS MULTI-IMAGE EMBEDS).
- **OPTION 3 (COMPONENTS V2)**: SENDS A DISCORD COMPONENTS V2 MESSAGE USING `components_v2` CONFIGURATION WITH CONTAINERS (`type: 17`), TEXT DISPLAYS (`type: 10`), SEPARATORS (`type: 14`), AND MEDIA GALLERIES (`type: 12`).
- **OPTION 0 (EXIT)**: EXITS THE CONSOLE CONTROL PANEL.
