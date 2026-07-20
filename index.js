const fs = require('fs');
const readline = require('readline');
const https = require('https');
const http = require('http');

function parseHexColor(hexStr) {
    if (!hexStr) return 3447003;
    const clean = String(hexStr).replace('#', '').replace('0x', '');
    const num = parseInt(clean, 16);
    return isNaN(num) ? 3447003 : num;
}

function loadJson(filePath) {
    try {
        if (!fs.existsSync(filePath)) {
            console.log(`\n[ERROR] FILE MISSING: ${filePath}`);
            return null;
        }
        const data = fs.readFileSync(filePath, 'utf8');
        return JSON.parse(data);
    } catch (err) {
        console.log(`\n[ERROR] FAILED TO READ/PARSE ${filePath}:`, err.message);
        return null;
    }
}

function sendWebhook(webhookUrl, payload) {
    return new Promise((resolve) => {
        if (!webhookUrl || webhookUrl.includes("YOUR_DISCORD_WEBHOOK_URL_HERE")) {
            console.log("\n[ERROR] WEBHOOK URL IS NOT CONFIGURED! PLEASE SET `webhook_url` IN config.json.");
            return resolve();
        }

        const data = JSON.stringify(payload);
        const urlObj = new URL(webhookUrl);
        const protocol = urlObj.protocol === 'https:' ? https : http;

        const options = {
            hostname: urlObj.hostname,
            port: urlObj.port || (urlObj.protocol === 'https:' ? 443 : 80),
            path: urlObj.pathname + urlObj.search,
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Content-Length': Buffer.byteLength(data),
                'User-Agent': 'DiscordWebhookConsole/1.0'
            }
        };

        const req = protocol.request(options, (res) => {
            let body = '';
            res.on('data', chunk => body += chunk);
            res.on('end', () => {
                if (res.statusCode === 200 || res.statusCode === 204) {
                    console.log("\n[SUCCESS] MESSAGE SENT SUCCESSFULLY TO DISCORD WEBHOOK!");
                } else {
                    console.log(`\n[ERROR] WEBHOOK FAILED (HTTP ${res.statusCode}): ${body}`);
                }
                resolve();
            });
        });

        req.on('error', (e) => {
            console.log(`\n[ERROR] REQUEST FAILED: ${e.message}`);
            resolve();
        });

        req.write(data);
        req.end();
    });
}

async function startConsole() {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout
    });

    const askQuestion = (query) => new Promise((res) => rl.question(query, res));

    while (true) {
        console.clear();
        console.log("=====================================================");
        console.log("        WEBHOOK CONSOLE CONTROL PANEL (JS)           ");
        console.log("                CREATED BY @CODE4TRAP                ");
        console.log("=====================================================");

        const config = loadJson('config.json');
        if (!config) {
            rl.close();
            return;
        }

        const webhookUrl = config.webhook_url;

        const messageData = loadJson('message.json');
        if (!messageData) {
            console.log("[ERROR] message.json MISSING OR INVALID.");
            break;
        }

        console.log("\n-----------------------------------------------------");
        console.log("PLEASE CHOOSE AN OPTION:");
        console.log("  [1] SEND MSG FROM MESSAGE.JSON IN SIMPLE TEXT");
        console.log("  [2] SEND MSG FROM MESSAGE.JSON IN EMBED");
        console.log("  [0] EXIT");
        console.log("-----------------------------------------------------");

        const choice = (await askQuestion("ENTER OPTION (1 / 2 / 0): ")).trim();

        if (choice === '1') {
            console.log("\n[ACTION] SENDING SIMPLE TEXT MESSAGE...");
            const simpleData = messageData.simple_text || messageData;
            const payload = {
                content: simpleData.content || ""
            };
            if (simpleData.username) payload.username = simpleData.username;
            if (simpleData.avatar_url) payload.avatar_url = simpleData.avatar_url;

            await sendWebhook(webhookUrl, payload);
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        } else if (choice === '2') {
            console.log("\n[ACTION] SENDING RICH EMBED MESSAGE...");
            const embedData = messageData.embed_message || messageData;
            const embedCfg = embedData.embed || embedData;

            const embed = {
                title: embedCfg.title || "",
                description: embedCfg.description || "",
                color: parseHexColor(embedCfg.color || "#FFFFFF")
            };

            // DROP IMAGE URL INTO EMBED OBJECT INSTEAD OF DISPLAYING PLAIN IMAGE URL TEXT
            if (embedCfg.image_url && embedCfg.image_url.trim()) {
                embed.image = { url: embedCfg.image_url.trim() };
            }
            if (embedCfg.thumbnail_url && embedCfg.thumbnail_url.trim()) {
                embed.thumbnail = { url: embedCfg.thumbnail_url.trim() };
            }
            const footerText = embedCfg.footer && embedCfg.footer.trim();
            const footerIcon = embedCfg.footer_icon_url && embedCfg.footer_icon_url.trim();
            if (footerText || footerIcon) {
                embed.footer = {};
                if (footerText) embed.footer.text = footerText;
                if (footerIcon) embed.footer.icon_url = footerIcon;
            }

            const payload = {
                embeds: [embed]
            };
            if (embedData.username) payload.username = embedData.username;
            if (embedData.avatar_url) payload.avatar_url = embedData.avatar_url;
            if (embedData.content && embedData.content.trim()) payload.content = embedData.content.trim();

            await sendWebhook(webhookUrl, payload);
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        } else if (choice === '0') {
            console.log("\nEXITING WEBHOOK CONSOLE. GOODBYE!");
            rl.close();
            break;
        } else {
            console.log("\n[INVALID INPUT] PLEASE SELECT OPTION 1, 2, OR 0.");
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        }
    }
}

startConsole();
