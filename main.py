import os
import sys
import json
import urllib.request
import urllib.error

def hex_to_int(hex_str):
    """CONVERT HEX COLOR STRING LIKE #00FF7F OR 0X00FF7F TO DECIMAL INTEGER FOR DISCORD EMBED."""
    if not hex_str:
        return 3447003  # DEFAULT BLUE
    clean_hex = str(hex_str).lstrip('#').replace('0x', '')
    try:
        return int(clean_hex, 16)
    except ValueError:
        return 3447003

def load_json_file(file_path):
    if not os.path.exists(file_path):
        print(f"[ERROR] FILE '{file_path}' NOT FOUND!")
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"[ERROR] FAILED TO PARSE '{file_path}': {e}")
        return None

def extract_image_urls(data):
    """Extract list of image URLs from config dictionary, supporting strings (single or space/newline/comma separated) or lists."""
    if not data:
        return []
    raw_sources = []
    for key in ["image_urls", "images", "image_url"]:
        val = data.get(key)
        if val:
            if isinstance(val, list):
                raw_sources.extend(val)
            elif isinstance(val, str):
                raw_sources.append(val)
    
    clean_urls = []
    for item in raw_sources:
        if isinstance(item, str):
            parts = item.replace('\r\n', ' ').replace('\n', ' ').replace(',', ' ').split()
            for part in parts:
                p = part.strip()
                if p and p not in clean_urls:
                    clean_urls.append(p)
    return clean_urls[:10]

MAX_CONTAINER_CHILDREN = 39   # Discord allows 40 total components per message; container itself is 1
MAX_TEXT_LENGTH = 4000        # Discord TextDisplay (type 10) content limit


def _split_text(text, max_len=MAX_TEXT_LENGTH):
    """Split text into chunks that fit within Discord's TextDisplay content limit."""
    if len(text) <= max_len:
        return [text]
    chunks = []
    while text:
        if len(text) <= max_len:
            chunks.append(text)
            break
        # Try to split on a newline boundary near the limit
        split_pos = text.rfind('\n', 0, max_len)
        if split_pos == -1:
            split_pos = max_len
        chunks.append(text[:split_pos].rstrip())
        text = text[split_pos:].lstrip('\n')
    return chunks


def build_v2_components(cfg):
    """Build Discord Components V2 payload using Containers (17), TextDisplay (10), and Separators (14)."""
    if not cfg:
        return []
    if "components" in cfg and isinstance(cfg["components"], list):
        return cfg["components"]

    container_components = []

    def add_text(content):
        """Add text as one or more TextDisplay blocks, splitting if over the 4000-char limit."""
        for chunk in _split_text(content):
            if len(container_components) >= MAX_CONTAINER_CHILDREN:
                return
            container_components.append({"type": 10, "content": chunk})

    def add_separator():
        if len(container_components) < MAX_CONTAINER_CHILDREN:
            container_components.append({"type": 14, "divider": True, "spacing": 1})

    # 1. Title
    title = cfg.get("title", "").strip()
    if title:
        title_content = title if title.startswith("#") else f"# {title}"
        add_text(title_content)
        add_separator()

    # 2. Description (split into blocks with separators)
    description = cfg.get("description", "").strip()
    if description:
        sections = [s.strip() for s in description.split("\n\n") if s.strip()]
        for sec in sections:
            if len(container_components) >= MAX_CONTAINER_CHILDREN:
                break
            add_text(sec)
            add_separator()

    # 3. Images (Markdown inside TextDisplay - Type 10)
    image_urls = extract_image_urls(cfg)
    if image_urls:
        img_markdown = " ".join([f"![image]({u})" for u in image_urls])
        add_text(img_markdown)
        add_separator()

    # 4. Footer
    footer = cfg.get("footer", "").strip()
    if footer:
        footer_content = footer if footer.startswith("-#") else f"-# {footer}"
        add_text(footer_content)
        add_separator()

    # Remove trailing separator
    if container_components and container_components[-1].get("type") == 14:
        container_components.pop()

    # Omit accent_color so there is NO side bar embed color!
    container = {
        "type": 17,
        "components": container_components
    }

    return [container]

def send_webhook(webhook_url, payload):
    if not webhook_url or "YOUR_DISCORD_WEBHOOK_URL_HERE" in webhook_url:
        print("\n[ERROR] WEBHOOK URL IS NOT CONFIGURED! PLEASE SET `webhook_url` IN config.json.")
        return

    # Automatically append with_components=true when using components V2
    target_url = webhook_url
    if payload.get("flags") == 32768 or "components" in payload:
        if "with_components=true" not in target_url:
            target_url += ("&" if "?" in target_url else "?") + "with_components=true"

    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        target_url,
        data=data,
        headers={
            'Content-Type': 'application/json',
            'User-Agent': 'DiscordWebhookConsole/1.0'
        },
        method='POST'
    )
    
    try:
        with urllib.request.urlopen(req) as response:
            if response.status in (200, 204):
                print("\n[SUCCESS] MESSAGE SENT SUCCESSFULLY TO DISCORD WEBHOOK!")
            else:
                print(f"\n[INFO] RESPONSE STATUS: {response.status}")
    except urllib.error.HTTPError as e:
        error_body = e.read().decode('utf-8', errors='ignore')
        print(f"\n[ERROR] WEBHOOK FAILED (HTTP {e.code}): {e.reason}")
        print(f"[DETAILS] {error_body}")
    except urllib.error.URLError as e:
        print(f"\n[ERROR] CONNECTION ERROR: {e.reason}")
    except Exception as e:
        print(f"\n[ERROR] UNEXPECTED ERROR: {e}")

def main():
    while True:
        os.system('cls' if os.name == 'nt' else 'clear')
        print("=====================================================")
        print("        WEBHOOK CONSOLE CONTROL PANEL (PY)           ")
        print("                CREATED BY @CODE4TRAP                ")
        print("=====================================================")
        
        config = load_json_file("config.json")
        if not config:
            break
            
        webhook_url = config.get("webhook_url", "").strip()

        # RE-READ MESSAGE.JSON ON EACH OPERATION SO EDITS TO JSON TAKE EFFECT WITHOUT RESTARTING!
        message_data = load_json_file("message.json")
        if not message_data:
            print("[ERROR] message.json MISSING OR INVALID.")
            break

        print("\n-----------------------------------------------------")
        print("PLEASE CHOOSE AN OPTION:")
        print("  [1] SEND MSG FROM MESSAGE.JSON IN SIMPLE TEXT")
        print("  [2] SEND MSG FROM MESSAGE.JSON IN EMBED")
        print("  [3] SEND MSG FROM MESSAGE.JSON IN COMPONENTS V2 (CONTAINER & SEPARATORS)")
        print("  [0] EXIT")
        print("-----------------------------------------------------")
        
        choice = input("ENTER OPTION (1 / 2 / 3 / 0): ").strip()
        
        if choice == "1":
            print("\n[ACTION] SENDING SIMPLE TEXT MESSAGE...")
            simple_data = message_data.get("simple_text", message_data)
            payload = {}
            
            if simple_data.get("username"):
                payload["username"] = simple_data["username"]
            if simple_data.get("avatar_url"):
                payload["avatar_url"] = simple_data["avatar_url"]
                
            content = simple_data.get("content", "")
            image_urls = extract_image_urls(simple_data)
            if image_urls:
                extra_urls = [u for u in image_urls if u not in content]
                if extra_urls:
                    content = (content + "\n" + "\n".join(extra_urls)).strip()
                    
            payload["content"] = content
            
            send_webhook(webhook_url, payload)
            input("\nPRESS ENTER TO REFRESH CONSOLE...")
            
        elif choice == "2":
            print("\n[ACTION] SENDING RICH EMBED MESSAGE...")
            embed_data = message_data.get("embed_message", message_data)
            embed_cfg = embed_data.get("embed", embed_data)
            
            color_str = str(embed_cfg.get("color", "")).strip()
            embed = {
                "title": embed_cfg.get("title", ""),
                "description": embed_cfg.get("description", "")
            }
            if color_str and color_str.lower() not in ["none", "transparent", "0", "false"]:
                embed["color"] = hex_to_int(color_str)
            
            embed_link = embed_cfg.get("url", "").strip()
            if embed_link:
                embed["url"] = embed_link
                
            image_urls = extract_image_urls(embed_cfg)
            if image_urls:
                embed["image"] = {"url": image_urls[0]}
                
            thumbnail_url = embed_cfg.get("thumbnail_url", "").strip()
            if thumbnail_url:
                embed["thumbnail"] = {"url": thumbnail_url}
                
            footer_text = embed_cfg.get("footer", "").strip()
            footer_icon = embed_cfg.get("footer_icon_url", "").strip()
            if footer_text or footer_icon:
                embed["footer"] = {}
                if footer_text: embed["footer"]["text"] = footer_text
                if footer_icon: embed["footer"]["icon_url"] = footer_icon
                
            embeds = [embed]
            for extra_url in image_urls[1:10]:
                extra_embed = {"image": {"url": extra_url}}
                if embed_link:
                    extra_embed["url"] = embed_link
                embeds.append(extra_embed)
                
            payload = {
                "embeds": embeds
            }
            
            if embed_data.get("username"):
                payload["username"] = embed_data["username"]
            if embed_data.get("avatar_url"):
                payload["avatar_url"] = embed_data["avatar_url"]
            if embed_data.get("content"):
                payload["content"] = embed_data["content"]
                
            send_webhook(webhook_url, payload)
            input("\nPRESS ENTER TO REFRESH CONSOLE...")
            
        elif choice == "3":
            print("\n[ACTION] SENDING COMPONENTS V2 MESSAGE (CONTAINER & SEPARATORS)...")
            comp_data = message_data.get("components_v2", message_data.get("embed_message", message_data))
            comp_cfg = comp_data.get("embed", comp_data)
            
            components = build_v2_components(comp_cfg)
            
            payload = {
                "flags": 32768,
                "components": components
            }
            
            if comp_data.get("username"):
                payload["username"] = comp_data["username"]
            if comp_data.get("avatar_url"):
                payload["avatar_url"] = comp_data["avatar_url"]
                
            send_webhook(webhook_url, payload)
            input("\nPRESS ENTER TO REFRESH CONSOLE...")
            
        elif choice == "0":
            print("\nEXITING WEBHOOK CONSOLE. GOODBYE!")
            break
        else:
            print("\n[INVALID INPUT] PLEASE SELECT OPTION 1, 2, OR 0.")
            input("\nPRESS ENTER TO REFRESH CONSOLE...")

if __name__ == "__main__":
    main()
