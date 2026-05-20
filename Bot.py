import telebot
import sqlite3
import threading
import time
import requests
import uuid
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

TOKEN = "8291811918:AAFIHqDS4kKAPYZfztlcMoV5Ar48f4DCv7U"
CHANNEL_USERNAME = "aditimistrylinks"
verified_users = {}
valid_tokens = {}
token_videos = {}
EARNING_LINK = "https://lnbz.la/EGuOT"
API_KEY = "22cc9a7cd675d86bec8f8eff72248f511219ba6f"
API_KEY = "7de3404bacf988962469bdddc5e2cb3d568ecbab"

def shorten_link(url):

    api_url = f"https://exe.io/api?api={API_KEY}&url={url}&format=text"

    response = requests.get(api_url)
    return response.text.strip()
bot = telebot.TeleBot(TOKEN)

# =========================
# DATABASE
# =========================

conn = sqlite3.connect("users.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute('''
CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    username TEXT
)
''')

conn.commit()

# =========================
# VIDEOS
# =========================

VIDEOS = {

    "video1": {
        "title": "🎬 Video 1",
        "file_id": "BAACAgUAAxkBAAOUagv3cRorVdE8DIE__viN3BCaeMcAAvQbAAKxMWFUGbFLU23PbXA7BA"
    },

    "video2": {
        "title": "🎥 Video 2",
        "file_id": "BAACAgUAAxkBAAOWagv4JSRyVjgHYfm1FAqfJ5DQIH0AAvgbAAKxMWFUw36ACuzmTns7BA"
    },

    "video3": {
        "title": "🔥 Video 3",
        "file_id": "BAACAgUAAxkBAAOYagv4jfznmG-1m9M4Di1z5H8UYo4AAvkbAAKxMWFUsD99Jjt8Hak7B"
    },

    "video4": {
        "title": "🔥 Video 4",
        "file_id": "BAACAgUAAxkBAAOaagv4_XT4f5bU-MNRUG_CveWC40MAAvsbAAKxMWFUZHeV-nHT2Ds7BA"
    }

}

ADMIN_ID = 123456789

@bot.message_handler(commands=['users'])
def users(message):

    if message.from_user.id != ADMIN_ID:
        return

    cursor.execute("SELECT COUNT(*) FROM users")
    total = cursor.fetchone()[0]

    bot.reply_to(message, f"Total users: {total}")

# =========================
# RUN BOT
# =========================

print("Bot running...")
@bot.message_handler(content_types=['video'])
def get_video(message):

    file_id = message.video.file_id

    print("VIDEO FILE ID:")
    print(file_id)

    bot.reply_to(
        message,
        "Video saved successfully!"
    )
@bot.message_handler(commands=['video'])
def send_video(message):

    user_id = message.from_user.id

    if user_id not in verified_users:

       bot.reply_to(
           message,
           "❌ You must complete verification first using /start"
        )
       return

    user_data = verified_users[user_id]

    if time.time() > user_data["time"]:

       del verified_users[user_id]

       bot.reply_to(
           message,
           "❌ Verification expired!\nPlease verify again."
       )
       return

    video_key = user_data["video"]

    video_file = VIDEOS[video_key]["file_id"]
    msg = bot.send_video(
        message.chat.id,
        video_file,
        caption="⚠️ This video will be deleted automatically after 15 minutes.\nForward it to Saved Messages to keep it."
    )

    def delete_video():
        bot.delete_message(
            message.chat.id,
            msg.message_id
        )

    threading.Timer(900, delete_video).start()

    del verified_users[user_id]
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):

    user_id = call.from_user.id

    video_key = call.data

    token = str(uuid.uuid4())[:8]

    valid_tokens[token] = time.time() + 900

    token_videos[token] = video_key

    telegram_link = f"https://t.me/Aditi_Mistry_Links_bot?start={token}"

    short_link = shorten_link(telegram_link)

    bot.send_message(
        call.message.chat.id,
        f"🔓 Open this link to unlock:\n{short_link}"
    )
@bot.message_handler(commands=['start'])
def start(message):

    user_id = message.from_user.id
    args = message.text.split()

    try:

        member = bot.get_chat_member(
            f"@aditimistrylinks",
            user_id
        )

        if member.status not in ['member', 'administrator', 'creator']:
            raise Exception

        # USER RETURNED FROM SHORT LINK
        if len(args) > 1:
 
           token = args[1]

           # INVALID TOKEN
           if token not in valid_tokens:

               bot.send_message(
                   message.chat.id,
                   "❌ Invalid or expired link!"
               )
               return

           # TOKEN EXPIRED
           if time.time() > valid_tokens[token]:

               del valid_tokens[token]

               bot.send_message(
                   message.chat.id,
                   "❌ Link expired!"
               )
               return

           # DELETE TOKEN AFTER USE
           del valid_tokens[token]

           # VERIFY USER
           verified_users[user_id] = {
               "time": time.time() + 900,
               "video": token_videos[token]
           }

           bot.send_message(
               message.chat.id,
               "✅ Link verification completed!\n\nNow send /video"
           )

        else:

             markup = InlineKeyboardMarkup()

             for key, value in VIDEOS.items():

                 markup.add(
                     InlineKeyboardButton(
                         value["title"],
                         callback_data=key
                     )
                )

             bot.send_photo(
                 message.chat.id,
                 "https://desibabe.io/_next/image?url=https://images.downloaddirect.xyz/1772877219587-562974443.webp&w=3840&q=75",
                 caption="🎬 Select a video below:",
                 reply_markup=markup
             )
             

    except Exception as e:

        print(e)

        bot.send_message(
            message.chat.id,
            f"ERROR:\n{e}"
        )
bot.infinity_polling()