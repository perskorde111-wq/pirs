TELEGRAM AI BOT — SETUP GUIDE

WHAT THIS PROJECT DOES
- Chats in English as Julia, a clearly identified fictional AI character.
- Clearly identifies itself as a fictional AI character.
- Offers an optional pack of 2 AI-generated photos + 2 short AI-generated videos.
- Charges 400 Telegram Stars (currency XTR).
- Sends the four media files only after Telegram confirms successful payment.

IMPORTANT
- The bot code is ready, but the four media files are NOT included.
- You must add your own AI-generated media that you have rights to use:
    media/photo_1.jpg
    media/photo_2.jpg
    media/video_1.mp4
    media/video_2.mp4
- Keep the character visibly fictional/AI-generated; do not present it as a real person.
- This setup is for non-explicit, non-sexual content only.
- API usage may cost money separately from a ChatGPT subscription.
- If you are under 18, ask a parent/guardian to help set up accounts and payments.
- Never share your bot token or API key. If exposed, revoke and replace them.

STEP 1 — CREATE YOUR TELEGRAM BOT
1. Open https://t.me/BotFather
2. Send /newbot
3. Follow the prompts and copy the bot token.
4. Keep the token private.

STEP 2 — GET AN OPENAI API KEY
1. Open https://platform.openai.com/api-keys
2. Create an API key (with a parent/guardian's help if you are under 18).
3. Keep the key private. API billing is separate from ChatGPT.

STEP 3 — SET UP THE PROJECT
1. Download and unzip telegram_ai_bot_ready.zip.
2. Install Python 3.10 or newer on a computer/server.
3. Copy .env.example and rename the copy to .env.
4. Open .env and paste your two keys after the equals signs.
5. Do not send .env to anyone or upload it publicly.

STEP 4 — INSTALL AND RUN
Open Terminal/Command Prompt in the project folder and run:

    python -m pip install -r requirements.txt
    python main.py

Then open your bot in Telegram and send /start.
Use /pack to view the optional purchase.

STEP 5 — ADD THE MEDIA
Put your four AI-generated, non-explicit files in the media folder using the exact names above.
Restart the bot after adding them.

RUNNING 24/7
The computer must remain on while the bot is running. For 24/7 operation, deploy it to a trusted hosting provider and keep the .env secrets private.

TELEGRAM STARS
The invoice is configured for 400 Stars (XTR). Test the full purchase flow before sharing the bot. Check Telegram's current bot payments documentation for any platform-specific requirements.
