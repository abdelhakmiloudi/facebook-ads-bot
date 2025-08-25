from telegram import (
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)

TOKEN = "8459895846:AAGyRnmr1cyzXxf8fh_umLMnf6OcMzinLWE"
ADMIN_CHAT_ID = 862425479

CHOOSING_TYPE, GET_TEXT, GET_VIDEO, GET_WILAYA, GET_GENDER, GET_AGE, GET_BUDGET, GET_DAYS, GET_PHONE, CONFIRM = range(10)

main_keyboard = ReplyKeyboardMarkup(
    [
        [KeyboardButton("🚀 إعداد حملة إعلانية")],
        [KeyboardButton("🔄 بدء من جديد")]
    ],
    resize_keyboard=True
)

wilayas_buttons = [
    ["الجزائر", "وهران", "قسنطينة", "سطيف"],
    ["تيزي وزو", "باتنة", "عنابة", "بجاية"],
    ["أدرار", "البليدة", "الجلفة", "المدية"],
    ["كل الولايات"]
]

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 مرحبًا بك في بوت الحملات الإعلانية!\n\n"
        "اضغط على '🚀 إعداد حملة إعلانية' للبدء أو '🔄 بدء من جديد' لإعادة الإعداد.",
        reply_markup=main_keyboard
    )
    return CHOOSING_TYPE

async def choose_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.text == "🔄 بدء من جديد":
        return await start(update, context)

    context.user_data.clear()
    keyboard = [
        ["💬 تفاعل بالرسائل", "🛒 مبيعات في الرسائل"],
        ["📈 زيادة التفاعل", "❤️ زيادة المعجبين"]
    ]
    await update.message.reply_text("📌 اختر نوع الحملة:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return GET_TEXT

async def get_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["type"] = update.message.text
    if context.user_data["type"] == "❤️ زيادة المعجبين":
        await update.message.reply_text("🎥 أرسل مقطع الفيديو الذي سيتم استخدامه في الحملة:")
        return GET_VIDEO
    else:
        await update.message.reply_text("✍️ أرسل نص الإعلان الذي تريد استخدامه:")
        return GET_WILAYA

async def get_video(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.video:
        context.user_data["video"] = update.message.video.file_id
        await update.message.reply_text("📍 اختر الولايات المستهدفة:", reply_markup=ReplyKeyboardMarkup(wilayas_buttons, resize_keyboard=True))
        return GET_WILAYA
    else:
        await update.message.reply_text("❗ أرسل فيديو صالح من فضلك.")
        return GET_VIDEO

async def get_wilaya(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["wilaya"] = update.message.text
    keyboard = [["👨 ذكر", "👩 أنثى", "👥 كلاهما"]]
    await update.message.reply_text("👥 حدد الجنس المستهدف:", reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True))
    return GET_GENDER

async def get_gender(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["gender"] = update.message.text
    await update.message.reply_text("📅 حدد الفئة العمرية (مثال: 18-35):")
    return GET_AGE

async def get_age(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["age"] = update.message.text
    await update.message.reply_text("💰 ما هي الميزانية اليومية بالدولار؟ (الحد الأدنى 5$):")
    return GET_BUDGET

async def get_budget(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        budget = float(update.message.text)
        if budget < 5:
            raise ValueError
        context.user_data["budget_per_day"] = budget
        days_keyboard = [["3", "4", "5", "6"], ["7", "8", "9", "10"]]
        await update.message.reply_text("📆 اختر عدد أيام الحملة:", reply_markup=ReplyKeyboardMarkup(days_keyboard, resize_keyboard=True))
        return GET_DAYS
    except:
        await update.message.reply_text("⚠️ الحد الأدنى هو 5 دولار، أعد المحاولة:")
        return GET_BUDGET

async def get_days(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        days = int(update.message.text)
        context.user_data["days"] = days
        await update.message.reply_text("📞 أرسل رقم هاتفك للتأكيد:")
        return GET_PHONE
    except:
        await update.message.reply_text("❗ اختر عدد الأيام من الأزرار فقط.")
        return GET_DAYS

async def get_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["phone"] = update.message.text
    total_dzd = context.user_data["budget_per_day"] * context.user_data["days"] * 290

    summary = f"""
📌 النوع: {context.user_data['type']}
📝 المحتوى: {'فيديو' if context.user_data.get('video') else 'نص عادي'}
📍 الولايات: {context.user_data['wilaya']}
👥 الجنس: {context.user_data['gender']}
📅 العمر: {context.user_data['age']}
💵 الميزانية اليومية: {context.user_data['budget_per_day']} $
📆 عدد الأيام: {context.user_data['days']}
💰 السعر الكلي بالدينار: {int(total_dzd)} دج
📞 رقم الهاتف: {context.user_data['phone']}
"""

    keyboard = [
        [InlineKeyboardButton("✅ تأكيد الطلب", callback_data="confirm")],
        [InlineKeyboardButton("🔁 تعديل الحملة", callback_data="restart")]
    ]
    await update.message.reply_text("🔍 راجع ملخص الحملة:", reply_markup=InlineKeyboardMarkup(keyboard))
    await update.message.reply_text(summary)
    return CONFIRM

async def confirm_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    await query.edit_message_text("✅ تم تأكيد طلبك وسيتم التواصل معك قريبًا.")
    total_dzd = context.user_data["budget_per_day"] * context.user_data["days"] * 290

    summary = (
        f"📢 طلب جديد من عميل:\n\n"
        f"📌 النوع: {context.user_data['type']}\n"
        f"📝 المحتوى: {'فيديو' if context.user_data.get('video') else 'نص عادي'}\n"
        f"📍 الولايات: {context.user_data['wilaya']}\n"
        f"👥 الجنس: {context.user_data['gender']}\n"
        f"📅 العمر: {context.user_data['age']}\n"
        f"💵 الميزانية اليومية: {context.user_data['budget_per_day']} $\n"
        f"📆 عدد الأيام: {context.user_data['days']}\n"
        f"💰 السعر الكلي بالدينار: {int(total_dzd)} دج\n"
        f"📞 رقم الهاتف: {context.user_data['phone']}"
    )

    await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=summary)
    return ConversationHandler.END

if __name__ == "__main__":
    app = ApplicationBuilder().token(TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            CHOOSING_TYPE: [MessageHandler(filters.Regex("🚀 إعداد حملة إعلانية|🔄 بدء من جديد"), choose_type)],
            GET_TEXT: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_text)],
            GET_VIDEO: [MessageHandler(filters.VIDEO, get_video)],
            GET_WILAYA: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_wilaya)],
            GET_GENDER: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_gender)],
            GET_AGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_age)],
            GET_BUDGET: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_budget)],
            GET_DAYS: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_days)],
            GET_PHONE: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_phone)],
            CONFIRM: [CallbackQueryHandler(confirm_order, pattern="^confirm$"),
                      CallbackQueryHandler(start, pattern="^restart$")],
        },
        fallbacks=[],
    )

    app.add_handler(conv_handler)
    app.run_polling()
