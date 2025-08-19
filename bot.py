import os
import sys
import subprocess

# ================== AUTO-INSTALL REQUIREMENTS ==================
REQUIRED = [
    "pyrogram==2.0.106",
    "tgcrypto==1.2.5",
    "ffmpeg-python==0.2.0",
    "aiofiles==24.1.0",
    "psutil==7.0.0"
]

def install_requirements():
    for pkg in REQUIRED:
        try:
            __import__(pkg.split("==")[0])
        except ImportError:
            print(f"📦 Installing {pkg}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", pkg])

install_requirements()
import os
import asyncio
import time
from pyrogram import Client, filters
from pyrogram.types import Message
import subprocess

# ================== CONFIG (RESET EACH RESTART) ==================
CONFIG = {
    "owner_id": 7618970437,
    "admins": [5903220023, 6959781520],
    "watermark_text": "Oᴛᴀᴋᴜ Sʏɴᴅɪᴄᴀᴛᴇ",
    "watermark_position": "top-left",  # options: top-left, top-right, bottom-left, bottom-right
    "artist": "Otaku Syndicate",
    "comment": "By Otaku Syndicate",
    "subtitle_names": ["Otaku Syndicate"],
    "audio_names": ["Otaku Syndicate"],
    "thumbnail": None,
    "bot_token": "8265024006:AAHndxMCM_KqMOfR4tx4DAsr6pOhUvQmpbo",
    "max_file_size": 500 * 1024 * 1024
}

# ================== BOT ==================
app = Client("watermark_bot", bot_token=CONFIG["bot_token"])

# ================== HELPERS ==================
def is_admin(user_id: int):
    return user_id == CONFIG["owner_id"] or user_id in CONFIG["admins"]

async def progress_for_pyrogram(current, total, message: Message, action: str, start_time):
    now = time.time()
    diff = now - start_time
    if diff == 0:
        diff = 1
    percentage = current * 100 / total
    speed = current / diff
    eta = (total - current) / speed
    try:
        await message.edit_text(
            f"{action} {percentage:.2f}%\n"
            f"{humanbytes(current)} of {humanbytes(total)}\n"
            f"Speed: {humanbytes(speed)}/s | ETA: {time_formatter(eta)}"
        )
    except:
        pass

def humanbytes(size):
    if not size:
        return "0B"
    power = 2**10
    n = 0
    Dic_powerN = {0: 'B', 1: 'KB', 2: 'MB', 3: 'GB', 4: 'TB'}
    while size > power:
        size /= power
        n += 1
    return f"{round(size,2)} {Dic_powerN[n]}"

def time_formatter(seconds: int) -> str:
    result = ""
    seconds = int(seconds)
    days, remainder = divmod(seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, seconds = divmod(remainder, 60)
    if days:
        result += f"{days}d"
    if hours:
        result += f"{hours}h"
    if minutes:
        result += f"{minutes}m"
    if seconds:
        result += f"{seconds}s"
    return result

def get_position_filter(position: str):
    if position == "top-left":
        return "x=10:y=10"
    elif position == "top-right":
        return "x=w-tw-10:y=10"
    elif position == "bottom-left":
        return "x=10:y=h-th-10"
    elif position == "bottom-right":
        return "x=w-tw-10:y=h-th-10"
    else:
        return position  # custom "x:y"

async def run_ffmpeg(input_file, output_file, new_title, message: Message):
    pos = get_position_filter(CONFIG["watermark_position"])

    cmd = [
        "ffmpeg", "-y", "-i", input_file,
        "-vf", f"drawtext=text='{CONFIG['watermark_text']}':fontsize=24:fontcolor=white:{pos}",
        "-map", "0", "-c:v", "libx264", "-preset", "fast", "-crf", "23",
        "-c:a", "copy", "-c:s", "copy",
        "-metadata", f"title={new_title}",
        "-metadata", f"artist={CONFIG['artist']}",
        "-metadata", f"comment={CONFIG['comment']}",
        "-progress", "pipe:1", "-nostats", output_file
    ]

    process = await asyncio.create_subprocess_exec(
        *cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
    )
    while True:
        line = await process.stdout.readline()
        if not line:
            break
        decoded = line.decode(errors="ignore").strip()
        if "out_time_ms=" in decoded:
            ms = int(decoded.split("=")[1])
            await message.edit_text(f"⚙️ Processing... {ms/1000000:.2f}s elapsed")
    await process.wait()
    return output_file

# ================== COMMANDS ==================
@app.on_message(filters.command("start"))
async def start_cmd(client, message):
    if not is_admin(message.from_user.id):
        await message.reply("❌ You are not authorized to use me.")
        return
    await message.reply("👋 Welcome to the Otaku Syndicate Watermark Bot!\n\n"
                        "Send me a video (max 500MB).\n"
                        "I will ask for a new filename, then add watermark, replace metadata, and re-upload.")

@app.on_message(filters.command("admins"))
async def list_admins(client, message):
    if not is_admin(message.from_user.id):
        return
    text = f"👑 Owner: {CONFIG['owner_id']}\n👥 Admins:\n"
    for a in CONFIG["admins"]:
        text += f"- {a}\n"
    await message.reply(text)

@app.on_message(filters.command("addadmin"))
async def add_admin(client, message):
    if not is_admin(message.from_user.id):
        return
    try:
        new_id = int(message.text.split()[1])
        if new_id not in CONFIG["admins"] and new_id != CONFIG["owner_id"]:
            CONFIG["admins"].append(new_id)
            await message.reply(f"✅ Added {new_id} as admin")
    except:
        await message.reply("Usage: /addadmin <user_id>")

@app.on_message(filters.command("removeadmin"))
async def remove_admin(client, message):
    if not is_admin(message.from_user.id):
        return
    try:
        rem_id = int(message.text.split()[1])
        if rem_id == CONFIG["owner_id"]:
            await message.reply("❌ Cannot remove owner")
            return
        if rem_id in CONFIG["admins"]:
            CONFIG["admins"].remove(rem_id)
            await message.reply(f"✅ Removed {rem_id}")
    except:
        await message.reply("Usage: /removeadmin <user_id>")

@app.on_message(filters.command("text"))
async def set_text(client, message):
    if not is_admin(message.from_user.id):
        return
    txt = message.text.split(" ", 1)[1]
    CONFIG["watermark_text"] = txt
    await message.reply(f"✅ Watermark text set to {txt}")

@app.on_message(filters.command("position"))
async def set_position(client, message):
    if not is_admin(message.from_user.id):
        return
    pos = message.text.split(" ", 1)[1]
    CONFIG["watermark_position"] = pos
    await message.reply(f"✅ Watermark position set to {pos}")

@app.on_message(filters.command("meta"))
async def set_meta(client, message):
    if not is_admin(message.from_user.id):
        return
    text = message.text.split(" ", 1)[1]
    parts = text.split()
    for part in parts:
        if part.startswith("artist="):
            CONFIG["artist"] = part.split("=",1)[1]
        elif part.startswith("comment="):
            CONFIG["comment"] = part.split("=",1)[1]
        elif part.startswith("subs="):
            CONFIG["subtitle_names"] = part.split("=",1)[1].split(",")
        elif part.startswith("audio="):
            CONFIG["audio_names"] = part.split("=",1)[1].split(",")
    await message.reply("✅ Metadata updated")

@app.on_message(filters.command("clear_meta"))
async def clear_meta(client, message):
    if not is_admin(message.from_user.id):
        return
    CONFIG["artist"] = "Otaku Syndicate"
    CONFIG["comment"] = "By Otaku Syndicate"
    CONFIG["subtitle_names"] = ["Otaku Syndicate"]
    CONFIG["audio_names"] = ["Otaku Syndicate"]
    await message.reply("✅ Metadata reset to defaults")

@app.on_message(filters.photo)
async def save_thumbnail(client, message):
    if not is_admin(message.from_user.id):
        return
    thumb_path = f"thumb_{message.from_user.id}.jpg"
    await message.download(file_name=thumb_path)
    CONFIG["thumbnail"] = thumb_path
    await message.reply("✅ Thumbnail saved")

# ================== VIDEO HANDLER ==================
file_requests = {}

@app.on_message(filters.video | filters.document)
async def handle_video(client, message):
    if not is_admin(message.from_user.id):
        await message.reply("❌ You are not authorized to use me.")
        return

    file_size = message.video.file_size if message.video else message.document.file_size
    if file_size > CONFIG["max_file_size"]:
        await message.reply("❌ File too large. Max 500MB allowed.")
        return

    old_name = message.video.file_name if message.video else message.document.file_name
    ask = await message.reply(
        f"Please Enter New Filename...\n\nOld File Name :- {old_name}",
        reply_to_message_id=message.id
    )
    file_requests[ask.id] = {"file": message, "old_name": old_name}

@app.on_message(filters.text)
async def filename_reply(client, message):
    if message.reply_to_message and message.reply_to_message.id in file_requests:
        data = file_requests.pop(message.reply_to_message.id)
        file_msg = data["file"]
        new_name = message.text.strip()
        if "." not in new_name:
            ext = os.path.splitext(data["old_name"])[1]
            new_name += ext

        try:
            await message.delete()
            await message.reply_to_message.delete()
        except:
            pass

        status = await file_msg.reply("📥 Downloading...")
        start = time.time()
        path = await file_msg.download(progress=progress_for_pyrogram, progress_args=(status, "📥 Downloading...", start))

        await status.edit("📝 I found metadata in your file, changing...")
        out_file = f"processed_{new_name}"

        await run_ffmpeg(path, out_file, new_name, status)
        await status.edit("✅ Metadata changed and watermark added! Uploading...")

        thumb = CONFIG["thumbnail"] if CONFIG["thumbnail"] else None
        await client.send_document(
            chat_id=file_msg.chat.id,
            document=out_file,
            thumb=thumb,
            file_name=new_name,
            progress=progress_for_pyrogram,
            progress_args=(status, "📤 Uploading...", start)
        )
        await status.edit(f"✅ Done!\n🎬 Title: {new_name}\n📦 Size: {humanbytes(os.path.getsize(out_file))}")

        os.remove(path)
        os.remove(out_file)

# ================== RUN ==================
app.run()
