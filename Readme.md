# Zyex — All-in-One Discord Bot






**Zyex** is a multipurpose All-in-One Discord bot built with **discord.py** by **FerenX Development**. It packs **22+ interactive categories** inside a clean `&help` dropdown UI — covering Antinuke Security, Moderation, Lavalink v4 Music, Tickets, Leveling, Giveaways, Voicemaster, AI commands, and an optional built-in Web Dashboard.

---

## Features (22+ Categories)

| Category | Highlights |
| :--- | :--- |
| **Security** | Antinuke, Whitelist, Extraowner protection |
| **Moderation & Automod** | Kick, Ban, Purge, Mute, Lock, Slowmode, Autorole, Snipe, Ghostping, Automod filters |
| **Logging** | Dedicated server event logging (`logging setup`, `enable`, `disable`, `reset`) |
| **Music (Lavalink v4)** | Spotify, YouTube, SoundCloud playback, multi-node support & synced lyrics (LRCLIB / Lavalink) |
| **Tickets & Staff** | Full ticket panel system with categories, management & custom staff application forms |
| **Community & Utility** | Greet & Farewell, Leveling & LiveLeaderboard, Giveaways, Voicemaster (Join2Create), Selfrole, Tracking, Suggestions, Feedback, Automation, Autopost, LastFm, Roleplay |
| **AI & Image Tools** | `ai ask`, `ai explain`, `ai analyze` (vision), AI chatbot channels, meme & background-removal tools |
| **Web Dashboard (Optional)** | Built-in web dashboard with Discord OAuth2 login |

---

## Quick Setup

### 1. Create Your Discord Bot
1. Open the [Discord Developer Portal](https://www.google.com/search?q=https%3A%2F%2Fdiscord.com%2Fdevelopers%2Fapplications) and click **New Application** (name it `Zyex` or your preferred bot name).
2. Go to the **Bot** tab and enable all three **Privileged Gateway Intents**:
   - **Presence Intent**
   - **Server Members Intent**
   - **Message Content Intent**
3. Click **Save Changes**, then click **Reset Token** and copy your **Bot Token**.
4. Open the **OAuth2** tab and copy your **Client ID** and **Client Secret**.

### 2. Install Dependencies
```bash
git clone https://github.com/sliceisop-j4l6/Zyex-AIO-Bot.git
cd Zyex-AIO-Bot
pip install -r requirements.txt
```

### 3. Configure `.env`
Duplicate `.env.example` and rename the copy to `.env`:
```bash
cp .env.example .env
```

Fill in the **Required** fields:
```env
DISCORD_TOKEN=YOUR_BOT_TOKEN
CLIENT_ID=YOUR_APPLICATION_ID
CLIENT_SECRET=YOUR_OAUTH_CLIENT_SECRET
DEVELOPER_ID=YOUR_DISCORD_USER_ID
TEAM_IDS=YOUR_DISCORD_USER_ID
```

Configure **Bot Branding, Nameplate & Lavalink v4 Music**:
```env
BOT_NAME=zyex
DEVELOPER_NAME=FerenX Development
BOT_PREFIX=&
BOT_STATUS_TYPE=streaming
STREAM_URL=https://www.twitch.tv/YOUR_CHANNEL

NAMEPLATE_ENABLED=true
NAMEPLATE_FONT=sakura
NAMEPLATE_EFFECT=gradient
NAMEPLATE_COLORS=#000000,#FFFFFF

LAVALINK_URI=https://your-lavalink-v4-host:443
LAVALINK_PASSWORD=your_lavalink_password
LAVALINK_SECURE=true
```

### 4. Launch the Bot
- **Local / VPS:**
  ```bash
  python main.py
  ```
- **Python Hosting Panel (Pterodactyl):**
  Go to the **Startup** tab, set **App Py File** to `main.py`, and start the server. Dependencies from `requirements.txt` install automatically, and you'll see SQLite WAL tuning and task loops activate once online.

### 5. Invite Zyex to Your Server
In **Discord Developer Portal → OAuth2 → URL Generator**:
1. Check **`bot`** and **`applications.commands`** under Scopes.
2. Check **`Administrator`** under Bot Permissions.
3. Open the generated URL to invite your bot, then run **`&help`** in your server.

---

## Optional `.env` Unlocks

You can leave these commented out for a fast setup, or enable them anytime to unlock extra features:

| Feature | `.env` Variables | What It Unlocks |
| :--- | :--- | :--- |
| **Built-In Web Dashboard** | `WEB_ENABLED=true`, `PUBLIC_URL`, `SESSION_SECRET` | Enables the web dashboard. Add `PUBLIC_URL/auth/callback` under **OAuth2 → Redirects** in the Discord Developer Portal. |
| **Branding & Custom Links** | `WEBSITE`, `STATUS_PAGE`, `INVITE_URL`, `HELP_BANNER_URL` | Customizes links and the banner shown in your bot's Help Panel. |
| **Logs & Webhooks** | `NOPREFIX_LOG_CHANNEL_ID`, `WEBHOOK_COMMANDS`, `WEBHOOK_GUILD_JOIN`, `WEBHOOK_GUILD_LEAVE`, `HOME_GUILD_ID` | Logs command usage, server joins/leaves, and no-prefix actions to Discord channels/webhooks. |
| **Image Commands** | `PEXELS_API_KEY` | Uses real Pexels photos for boy/couple image commands (falls back to anime images if unset). Free key at [pexels.com/api](https://www.google.com/search?q=https%3A%2F%2Fwww.pexels.com%2Fapi%2F). |
| **AI Commands & Vision** | `GROQ_API_KEY`, `GOOGLE_API_KEY`, `GROQ_MODEL`, `GEMINI_MODEL` | Unlocks `ai ask`, `ai explain`, `ai analyze` (image vision via Gemini), and AI chatbot channels. Free keys at [console.groq.com](https://www.google.com/search?q=https%3A%2F%2Fconsole.groq.com%2Fkeys) and [aistudio.google.com](https://www.google.com/search?q=https%3A%2F%2Faistudio.google.com%2Fapikey). |
| **Multi-Node Music & Lyrics** | `LAVALINK_NODES`, `MUSIC_DEFAULT_SOURCE`, `LYRICS_SOURCE` | Adds fallback Lavalink v4 nodes and customizes default search/synced lyrics sources. |

---

## Security Reminder
- **Never commit or share your `.env` file.** Make sure `.env` is listed in `.gitignore`.
- If your `DISCORD_TOKEN` or `CLIENT_SECRET` is ever exposed, reset it immediately in the Discord Developer Portal.

---

## Credits & Support
Made by **FerenX Development**. Join the FerenX Development Discord server (`#codes`) for updates, tutorials, and support.
