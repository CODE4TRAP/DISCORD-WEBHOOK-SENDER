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

function extractImageUrls(data) {
    if (!data) return [];
    const rawSources = [];
    ['image_urls', 'images', 'image_url'].forEach(key => {
        const val = data[key];
        if (val) {
            if (Array.isArray(val)) {
                rawSources.push(...val);
            } else if (typeof val === 'string') {
                rawSources.push(val);
            }
        }
    });

    const cleanUrls = [];
    rawSources.forEach(item => {
        if (typeof item === 'string') {
            const parts = item.replace(/\r\n/g, ' ').replace(/\n/g, ' ').replace(/,/g, ' ').split(/\s+/);
            parts.forEach(p => {
                const trimmed = p.trim();
                if (trimmed && !cleanUrls.includes(trimmed)) {
                    cleanUrls.push(trimmed);
                }
            });
        }
    });
    return cleanUrls.slice(0, 10);
}

function buildV2Components(cfg) {
    if (!cfg) return [];
    if (cfg.components && Array.isArray(cfg.components)) {
        return cfg.components;
    }

    const containerComponents = [];

    const title = cfg.title ? cfg.title.trim() : "";
    if (title) {
        const titleContent = title.startsWith("#") ? title : `# ${title}`;
        containerComponents.push({ type: 10, content: titleContent });
        containerComponents.push({ type: 14, divider: true, spacing: 1 });
    }

    const description = cfg.description ? cfg.description.trim() : "";
    if (description) {
        const sections = description.split("\n\n").map(s => s.trim()).filter(Boolean);
        sections.forEach(sec => {
            containerComponents.push({ type: 10, content: sec });
            containerComponents.push({ type: 14, divider: true, spacing: 1 });
        });
    }

    const imageUrls = extractImageUrls(cfg);
    if (imageUrls.length > 0) {
        const imgMarkdown = imageUrls.map(u => `![image](${u})`).join(" ");
        containerComponents.push({ type: 10, content: imgMarkdown });
        containerComponents.push({ type: 14, divider: true, spacing: 1 });
    }

    const footer = cfg.footer ? cfg.footer.trim() : "";
    if (footer) {
        const footerContent = footer.startsWith("-#") ? footer : `-# ${footer}`;
        containerComponents.push({ type: 10, content: footerContent });
        containerComponents.push({ type: 14, divider: true, spacing: 1 });
    }

    if (containerComponents.length > 0 && containerComponents[containerComponents.length - 1].type === 14) {
        containerComponents.pop();
    }

    // Omit accent_color so there is NO side bar embed color!
    const container = {
        type: 17,
        components: containerComponents
    };

    return [container];
}

function sendWebhook(webhookUrl, payload) {
    return new Promise((resolve) => {
        if (!webhookUrl || webhookUrl.includes("YOUR_DISCORD_WEBHOOK_URL_HERE")) {
            console.log("\n[ERROR] WEBHOOK URL IS NOT CONFIGURED! PLEASE SET `webhook_url` IN config.json.");
            return resolve();
        }

        let targetUrl = webhookUrl;
        if (payload.flags === 32768 || payload.components) {
            if (!targetUrl.includes("with_components=true")) {
                targetUrl += (targetUrl.includes("?") ? "&" : "?") + "with_components=true";
            }
        }

        const data = JSON.stringify(payload);
        const urlObj = new URL(targetUrl);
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
        console.log("  [3] SEND MSG FROM MESSAGE.JSON IN COMPONENTS V2 (CONTAINER & SEPARATORS)");
        console.log("  [0] EXIT");
        console.log("-----------------------------------------------------");

        const choice = (await askQuestion("ENTER OPTION (1 / 2 / 3 / 0): ")).trim();

        if (choice === '1') {
            console.log("\n[ACTION] SENDING SIMPLE TEXT MESSAGE...");
            const simpleData = messageData.simple_text || messageData;
            let content = simpleData.content || "";

            const imageUrls = extractImageUrls(simpleData);
            if (imageUrls.length > 0) {
                const extraUrls = imageUrls.filter(u => !content.includes(u));
                if (extraUrls.length > 0) {
                    content = (content + "\n" + extraUrls.join("\n")).trim();
                }
            }
            const payload = { content };
            if (simpleData.username) payload.username = simpleData.username;
            if (simpleData.avatar_url) payload.avatar_url = simpleData.avatar_url;

            await sendWebhook(webhookUrl, payload);
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        } else if (choice === '2') {
            console.log("\n[ACTION] SENDING RICH EMBED MESSAGE...");
            const embedData = messageData.embed_message || messageData;
            const embedCfg = embedData.embed || embedData;
            const colorStr = String(embedCfg.color || "").trim();
            const embed = {
                title: embedCfg.title || "",
                description: embedCfg.description || ""
            };
            if (colorStr && !["none", "transparent", "0", "false"].includes(colorStr.toLowerCase())) {
                embed.color = parseHexColor(colorStr);
            }

            const embedLink = embedCfg.url && embedCfg.url.trim();
            if (embedLink) {
                embed.url = embedLink;
            }

            const imageUrls = extractImageUrls(embedCfg);
            if (imageUrls.length > 0) {
                embed.image = { url: imageUrls[0] };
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

            const embeds = [embed];
            for (let i = 1; i < imageUrls.length && i < 10; i++) {
                const extraEmbed = { image: { url: imageUrls[i] } };
                if (embedLink) {
                    extraEmbed.url = embedLink;
                }
                embeds.push(extraEmbed);
            }

            const payload = { embeds };
            if (embedData.username) payload.username = embedData.username;
            if (embedData.avatar_url) payload.avatar_url = embedData.avatar_url;
            if (embedData.content && embedData.content.trim()) payload.content = embedData.content.trim();

            await sendWebhook(webhookUrl, payload);
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        } else if (choice === '3') {
            console.log("\n[ACTION] SENDING COMPONENTS V2 MESSAGE (CONTAINER & SEPARATORS)...");
            const compData = messageData.components_v2 || messageData.embed_message || messageData;
            const compCfg = compData.embed || compData;

            const components = buildV2Components(compCfg);

            const payload = {
                flags: 32768,
                components: components
            };

            if (compData.username) payload.username = compData.username;
            if (compData.avatar_url) payload.avatar_url = compData.avatar_url;

            await sendWebhook(webhookUrl, payload);
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        } else if (choice === '0') {
            console.log("\nEXITING WEBHOOK CONSOLE. GOODBYE!");
            rl.close();
            break;
        } else {
            console.log("\n[INVALID INPUT] PLEASE SELECT OPTION 1, 2, 3, OR 0.");
            await askQuestion("\nPRESS ENTER TO REFRESH CONSOLE...");
        }
    }
}

startConsole();
