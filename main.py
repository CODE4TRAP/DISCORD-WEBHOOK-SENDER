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

def send_webhook(webhook_url, payload):
    if not webhook_url or "YOUR_DISCORD_WEBHOOK_URL_HERE" in webhook_url:
        print("\n[ERROR] WEBHOOK URL IS NOT CONFIGURED! PLEASE SET `webhook_url` IN config.json.")
        return

    data = json.dumps(payload).encode('utf-8')
    req = urllib.request.Request(
        webhook_url,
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
        print("  [0] EXIT")
        print("-----------------------------------------------------")
        
        choice = input("ENTER OPTION (1 / 2 / 0): ").strip()
        
        if choice == "1":
            print("\n[ACTION] SENDING SIMPLE TEXT MESSAGE...")
            simple_data = message_data.get("simple_text", message_data)
            payload = {}
            
            if simple_data.get("username"):
                payload["username"] = simple_data["username"]
            if simple_data.get("avatar_url"):
                payload["avatar_url"] = simple_data["avatar_url"]
                
            payload["content"] = simple_data.get("content", "")
            
            send_webhook(webhook_url, payload)
            input("\nPRESS ENTER TO REFRESH CONSOLE...")
            
        elif choice == "2":
            print("\n[ACTION] SENDING RICH EMBED MESSAGE...")
            embed_data = message_data.get("embed_message", message_data)
            embed_cfg = embed_data.get("embed", embed_data)
            
            embed = {
                "title": embed_cfg.get("title", ""),
                "description": embed_cfg.get("description", ""),
                "color": hex_to_int(embed_cfg.get("color", "#FFFFFF"))
            }
            
            # SET EMBEDDED IMAGE OBJECT INSTEAD OF DUMPING RAW URL TEXT
            image_url = embed_cfg.get("image_url", "").strip()
            if image_url:
                embed["image"] = {"url": image_url}
                
            thumbnail_url = embed_cfg.get("thumbnail_url", "").strip()
            if thumbnail_url:
                embed["thumbnail"] = {"url": thumbnail_url}
                
            footer_text = embed_cfg.get("footer", "").strip()
            footer_icon = embed_cfg.get("footer_icon_url", "").strip()
            if footer_text or footer_icon:
                embed["footer"] = {}
                if footer_text: embed["footer"]["text"] = footer_text
                if footer_icon: embed["footer"]["icon_url"] = footer_icon
                
            payload = {
                "embeds": [embed]
            }
            
            if embed_data.get("username"):
                payload["username"] = embed_data["username"]
            if embed_data.get("avatar_url"):
                payload["avatar_url"] = embed_data["avatar_url"]
            if embed_data.get("content"):
                payload["content"] = embed_data["content"]
                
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
