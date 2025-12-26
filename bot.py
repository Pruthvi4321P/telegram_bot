import telebot
from telebot import types
import json
import os
import threading
from flask import Flask

# Flask app for Render health check
app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is alive!"

def run_web_server():
    # Render automatically sets a PORT environment variable
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

# --- Aapka Asli Bot Code ---
BOT_TOKEN = '8405258114:AAHzMNbNrhrym185198IDjc0jFypte6ThEg'
ADMIN_IDS = [5072524990, 6746870368]
bot = telebot.TeleBot(BOT_TOKEN)
DATA_FILE = 'data.json'

def get_default_data():
    return {
        'qr_code': None,
        'panel_file_headshot_location': None,
        'panel_file_only_headshot': None,
        'setup_video_headshot_location': None,
        'setup_video_only_headshot': None,
        'password_text_headshot_location': None,
        'password_text_only_headshot': None,
        'tutorial_video': None,
        'price_headshot_location': "15 Days: 100 Rs\n20 Days: 120 Rs\n30 Days: 180 Rs",
        'price_only_headshot': "15 Days: 100 Rs\n20 Days: 120 Rs\n30 Days: 180 Rs",
        'users': [],
        'buy_stats': {'headshot_location': 0, 'only_headshot': 0},
        'last_broadcast_count': 0
    }

def load_data():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'w') as f:
            json.dump(get_default_data(), f)
        return get_default_data()
    with open(DATA_FILE, 'r') as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            default = get_default_data()
            with open(DATA_FILE, 'w') as f2:
                json.dump(default, f2)
            return default

def save_data():
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f)

data = load_data()
pending_users = {}

@bot.message_handler(commands=['start'])
def start(message):
    if message.chat.id not in data['users']:
        data['users'].append(message.chat.id)
        save_data()
    if message.chat.id in ADMIN_IDS:
        show_admin_panel(message)
    else:
        show_user_panel(message)

def show_user_panel(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('🎮 Headshot + Location'), types.KeyboardButton('🔫 Only Headshot'))
    markup.add(types.KeyboardButton('🛒 Buy Panel'))
    welcome_text = (
        f"👋 Welcome {message.from_user.first_name}!\n\n"
        "🔥 This is the Free Fire Panel Seller Bot.\n"
        "Choose a service below to see payment info and QR code.\n\n"
        "⚙️ Features:\n"
        "- Headshot + Location\n"
        "- Only Headshot\n\n"
        "Make payment and contact admin after it."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=markup)

def show_admin_panel(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.add(types.KeyboardButton('✅ Set QR'))
    markup.add(types.KeyboardButton('📁 Set Headshot+Location File'), types.KeyboardButton('📁 Set Only Headshot File'))
    markup.add(types.KeyboardButton('🎥 Set HL Setup Video'), types.KeyboardButton('🎥 Set OH Setup Video'))
    markup.add(types.KeyboardButton('🔐 Set HL Password Text'), types.KeyboardButton('🔐 Set OH Password Text'))
    markup.add(types.KeyboardButton('🎓 Set Tutorial Video'), types.KeyboardButton('💸 Set Panel Price'))
    markup.add(types.KeyboardButton('📢 Alluser'))
    markup.add(types.KeyboardButton('📊 Buy Details'), types.KeyboardButton('👥 User Details'))
    bot.send_message(message.chat.id, "👨‍💼 Welcome Admin! Choose an option:", reply_markup=markup)

@bot.message_handler(func=lambda m: m.chat.id in ADMIN_IDS)
def handle_admin(message):
    if message.text == '✅ Set QR':
        bot.send_message(message.chat.id, "Send QR code image.")
        bot.register_next_step_handler(message, set_qr_code)
    elif message.text == '📁 Set Headshot+Location File':
        bot.send_message(message.chat.id, "Send the file for Headshot + Location panel.")
        bot.register_next_step_handler(message, set_headshot_location_file)
    elif message.text == '📁 Set Only Headshot File':
        bot.send_message(message.chat.id, "Send the file for Only Headshot panel.")
        bot.register_next_step_handler(message, set_only_headshot_file)
    elif message.text == '🎥 Set HL Setup Video':
        bot.send_message(message.chat.id, "Send setup video for Headshot + Location.")
        bot.register_next_step_handler(message, set_setup_video_hl)
    elif message.text == '🎥 Set OH Setup Video':
        bot.send_message(message.chat.id, "Send setup video for Only Headshot.")
        bot.register_next_step_handler(message, set_setup_video_oh)
    elif message.text == '🔐 Set HL Password Text':
        bot.send_message(message.chat.id, "Send password as plain text for Headshot + Location.")
        bot.register_next_step_handler(message, set_password_text_hl)
    elif message.text == '🔐 Set OH Password Text':
        bot.send_message(message.chat.id, "Send password as plain text for Only Headshot.")
        bot.register_next_step_handler(message, set_password_text_oh)
    elif message.text == '🎓 Set Tutorial Video':
        bot.send_message(message.chat.id, "Send the tutorial video.")
        bot.register_next_step_handler(message, set_tutorial_video)
    elif message.text == '💸 Set Panel Price':
        bot.send_message(message.chat.id,
            "Send prices in this format:\n\nHeadshot + Location:\n15 Days: 100 Rs\n20 Days: 120 Rs\n30 Days: 180 Rs\n\nOnly Headshot:\n15 Days: 100 Rs\n20 Days: 120 Rs\n30 Days: 180 Rs")
        bot.register_next_step_handler(message, set_panel_prices)
    elif message.text == '📢 Alluser':
        bot.send_message(message.chat.id, "Send the broadcast message for all users:")
        bot.register_next_step_handler(message, broadcast_all_users)
    elif message.text == '📊 Buy Details':
        hl_count = data.get('buy_stats', {}).get('headshot_location', 0)
        oh_count = data.get('buy_stats', {}).get('only_headshot', 0)
        bot.send_message(message.chat.id, f"🧾 Buy Details:\n\n🎮 Headshot + Location: {hl_count} users\n🔫 Only Headshot: {oh_count} users")
    elif message.text == '👥 User Details':
        total = len(data['users'])
        broadcasted = data.get('last_broadcast_count', 0)
        bot.send_message(message.chat.id, f"👥 User Details:\n\n👤 Total Users: {total}\n📢 Last Broadcast Reached: {broadcasted} users")

def set_qr_code(msg):
    if msg.photo:
        data['qr_code'] = msg.photo[-1].file_id
        save_data()
        bot.send_message(msg.chat.id, "✅ QR set.")

def set_headshot_location_file(msg):
    if msg.document:
        data['panel_file_headshot_location'] = msg.document.file_id
        save_data()
        bot.send_message(msg.chat.id, "✅ File set.")

def set_only_headshot_file(msg):
    if msg.document:
        data['panel_file_only_headshot'] = msg.document.file_id
        save_data()
        bot.send_message(msg.chat.id, "✅ File set.")

def set_setup_video_hl(msg):
    if msg.video:
        data['setup_video_headshot_location'] = msg.video.file_id
        save_data()
        bot.send_message(msg.chat.id, "✅ Video set.")

def set_setup_video_oh(msg):
    if msg.video:
        data['setup_video_only_headshot'] = msg.video.file_id
        save_data()
        bot.send_message(msg.chat.id, "✅ Video set.")

def set_password_text_hl(msg):
    data['password_text_headshot_location'] = msg.text
    save_data()
    bot.send_message(msg.chat.id, "✅ Password set.")

def set_password_text_oh(msg):
    data['password_text_only_headshot'] = msg.text
    save_data()
    bot.send_message(msg.chat.id, "✅ Password set.")

def set_tutorial_video(msg):
    if msg.video:
        data['tutorial_video'] = msg.video.file_id
        save_data()
        bot.send_message(msg.chat.id, "✅ Tutorial video set.")

def set_panel_prices(msg):
    try:
        parts = msg.text.split("Only Headshot:")
        data['price_headshot_location'] = parts[0].replace("Headshot + Location:", "").strip()
        data['price_only_headshot'] = parts[1].strip()
        save_data()
        bot.send_message(msg.chat.id, "✅ Prices updated.")
    except:
        bot.send_message(msg.chat.id, "❌ Invalid format. Please follow the format exactly.")

@bot.message_handler(func=lambda m: m.text == '🎮 Headshot + Location')
def user_headshot_location(message):
    if data['qr_code']:
        bot.send_photo(message.chat.id, data['qr_code'],
            caption=f"📍 Headshot + Location Panel\n💰 Price:\n{data['price_headshot_location']}")
        bot.send_message(message.chat.id, "✅ Send your 12-digit UTR after payment:")
        pending_users[message.chat.id] = 'headshot_location'
    else:
        bot.send_message(message.chat.id, "⚠️ QR not set yet.")

@bot.message_handler(func=lambda m: m.text == '🔫 Only Headshot')
def user_only_headshot(message):
    if data['qr_code']:
        bot.send_photo(message.chat.id, data['qr_code'],
            caption=f"🎯 Only Headshot Panel\n💰 Price:\n{data['price_only_headshot']}")
        bot.send_message(message.chat.id, "✅ Send your 12-digit UTR after payment:")
        pending_users[message.chat.id] = 'only_headshot'
    else:
        bot.send_message(message.chat.id, "⚠️ QR not set yet.")

@bot.message_handler(func=lambda m: m.text == '🛒 Buy Panel')
def user_buy_panel(message):
    if data['tutorial_video']:
        bot.send_video(message.chat.id, data['tutorial_video'], caption="🎓 Tutorial Video")
    else:
        bot.send_message(message.chat.id, "⚠️ Tutorial video not available.")

@bot.message_handler(func=lambda m: m.chat.id not in ADMIN_IDS and m.text.isdigit() and len(m.text) == 12)
def handle_utr(message):
    panel_type = pending_users.get(message.chat.id)
    if panel_type:
        markup = types.InlineKeyboardMarkup()
        markup.add(
            types.InlineKeyboardButton("✅ Accept", callback_data=f"accept_{message.chat.id}"),
            types.InlineKeyboardButton("❌ Reject", callback_data=f"reject_{message.chat.id}")
        )
        for admin_id in ADMIN_IDS:
            bot.send_message(admin_id, f"📥 Payment request from {message.from_user.first_name}\nUTR: {message.text}\nService: {panel_type.replace('_', ' ').title()}", reply_markup=markup)
        bot.send_message(message.chat.id, "🕐 UTR sent to admin. Please wait for approval...")
    else:
        bot.send_message(message.chat.id, "❗ Please select a service and view the QR before sending UTR.")

@bot.callback_query_handler(func=lambda call: call.data.startswith('accept_') or call.data.startswith('reject_'))
def handle_callback(call):
    user_id = int(call.data.split('_')[1])
    is_accept = call.data.startswith('accept')
    try:
        bot.delete_message(call.message.chat.id, call.message.message_id)
    except:
        pass

    if is_accept:
        panel_type = pending_users.get(user_id)
        bot.send_message(user_id, "✅ Payment Verified!\nHere is your panel, setup video and password:")
        if panel_type == 'headshot_location':
            data['buy_stats']['headshot_location'] += 1
            if data['panel_file_headshot_location']:
                bot.send_document(user_id, data['panel_file_headshot_location'])
            if data['setup_video_headshot_location']:
                bot.send_video(user_id, data['setup_video_headshot_location'])
            if data['password_text_headshot_location']:
                bot.send_message(user_id, f"🔐 Password: `{data['password_text_headshot_location']}`", parse_mode='Markdown')
        elif panel_type == 'only_headshot':
            data['buy_stats']['only_headshot'] += 1
            if data['panel_file_only_headshot']:
                bot.send_document(user_id, data['panel_file_only_headshot'])
            if data['setup_video_only_headshot']:
                bot.send_video(user_id, data['setup_video_only_headshot'])
            if data['password_text_only_headshot']:
                bot.send_message(user_id, f"🔐 Password: `{data['password_text_only_headshot']}`", parse_mode='Markdown')

        save_data()
        bot.send_message(user_id, "📦 Files sent successfully!")
        bot.send_message(user_id,
            "⚠️ *Important Notice!*\n\n"
            "🎮 *Phle bot ID par laga ke 2 ya 3, ya to 4 ya 6 game khel ke dekhna...*\n"
            "🔄 Uske baad hi *real ID* ya koi bhi ID par lagana.\n"
            "🚫 Sidha *real ID* par mat lagana, pehle lagana *sikhna zaroori hai!*\n\n"
            "💡 Stay safe and follow instructions!", parse_mode='Markdown')
    else:
        bot.send_message(user_id, "❌ Payment Rejected.\nPlease pay and send your 12-digit UTR again.")
    bot.answer_callback_query(call.id, "Request handled")
    pending_users.pop(user_id, None)

def broadcast_all_users(message):
    sent_count = 0
    for user_id in data['users']:
        if user_id not in ADMIN_IDS:
            try:
                bot.send_message(user_id, f"📢 Broadcast:\n{message.text}")
                sent_count += 1
            except:
                continue
    data['last_broadcast_count'] = sent_count
    save_data()
    bot.send_message(message.chat.id, f"✅ Broadcast sent to {sent_count} users.")

# Start Flask in a separate thread
if __name__ == "__main__":
    threading.Thread(target=run_web_server, daemon=True).start()
    print("Health check server started. Starting bot polling...")
    bot.infinity_polling()
