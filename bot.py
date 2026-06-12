mport os
import io
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, MessageHandler, filters, ConversationHandler
from PIL import Image, ImageDraw

# تفعيل تسجيل الأخطاء
logging.basicConfig(level=logging.INFO)

# التوكن (سيتم وضعه في إعدادات الموقع لاحقاً)
TOKEN = os.getenv("TELEGRAM_TOKEN")

# مراحل البوت
GET_PHOTO, GET_PRICE, GET_FEATURES = range(3)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("أهلاً! أرسل صورة المنتج:")
    return GET_PHOTO

async def get_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    photo_file = await update.message.photo[-1].get_file()
    image_io = io.BytesIO()
    await photo_file.download_to_memory(image_io)
    image_io.seek(0)
    context.user_data['image_io'] = image_io
    await update.message.reply_text("تم! الآن أرسل السعر:")
    return GET_PRICE

async def get_price(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['price'] = update.message.text
    await update.message.reply_text("أرسل المميزات (بينها فاصلة ,):")
    return GET_FEATURES

async def get_features(update: Update, context: ContextTypes.DEFAULT_TYPE):
    features = update.message.text.split(',')
    image_io = context.user_data['image_io']
    base_image = Image.open(image_io).convert("RGBA")
    draw = ImageDraw.Draw(base_image)
    draw.rectangle([(0, base_image.height - 200), (base_image.width, base_image.height)], fill=(0, 0, 0, 150))
    draw.text((20, base_image.height - 180), f"Price: {context.user_data['price']}", fill=(255, 255, 0))
    for i, f in enumerate(features):
        draw.text((20, base_image.height - 150 + (i*30)), f"- {f}", fill=(255, 255, 255))
    
    final_io = io.BytesIO()
    base_image.convert("RGB").save(final_io, format='JPEG')
    final_io.seek(0)
    await context.bot.send_photo(chat_id=update.effective_chat.id, photo=final_io)
    return ConversationHandler.END

if __name__ == '__main__':
    application = ApplicationBuilder().token(TOKEN).build()
    # (تم اختصار الأوامر للتركيز على استقرار البوت)
    application.add_handler(ConversationHandler(entry_points=[CommandHandler('start', start)], states={GET_PHOTO: [MessageHandler(filters.PHOTO, get_photo)], GET_PRICE: [MessageHandler(filters.TEXT, get
