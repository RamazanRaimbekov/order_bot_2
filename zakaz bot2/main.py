from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton, \
    LabeledPrice
from telegram.ext import Updater, CommandHandler, MessageHandler, CallbackQueryHandler, Filters, ConversationHandler, \
    CallbackContext, PreCheckoutQueryHandler
import db

TOKEN = '8730471291:AAHLN5VGocHh0ziHFCiGjx1dyL6Z-UP6Jfg'
PROVIDER_TOKEN = '398062629:TEST:999999999_F91D8F69C042267444B74CC0B3C747757EB0E065'

(
    NAME,
    PHONE,
    LOCATION,
    MAIN_MENU,
    EDIT_NAME,
    EDIR_PHONE,
    SETTINGS_MENU,
    FOOD_MENU
) = range(8)


def start(update: Update, context: CallbackContext):
    user = db.get_user(update.effective_user.id)

    if user:
        return main_menu(update, context)

    update.message.reply_text("👤 Ism Familya kiriting: ")
    return NAME


def get_name(update, context):
    context.user_data['name'] = update.message.text
    update.message.reply_text("📞 Telefon raqamingizni yuboring: ",
                              reply_markup=ReplyKeyboardMarkup(
                                  [[KeyboardButton("Raqamingizni kiriting 📱", request_contact=True)]],
                                  resize_keyboard=True
                              ))
    return PHONE


def get_phone(update, context):
    context.user_data['phone'] = update.message.contact.phone_number
    update.message.reply_text("📍 Manzilingizni kiriting: ",
                              reply_markup=ReplyKeyboardMarkup(
                                  [[KeyboardButton("📍 Manzilingizni yuborish", request_location=True)]],
                                  resize_keyboard=True
                              ))
    return LOCATION


def get_location(update, context):
    loc = update.message.location

    db.add_user(
        update.effective_user.id,
        context.user_data['name'],
        context.user_data['phone'],
        loc.latitude,
        loc.longitude
    )

    update.message.reply_text("Ro'yhatdan o'tdingiz ✅")
    return main_menu(update, context)


# latitude — kenglik (Shimol ↔ Janub)
# longitude — uzunlik (G'arb ↔ Sharq)


def main_menu(update, context):
    update.message.reply_text("Asosiy menu: ",
                              reply_markup=ReplyKeyboardMarkup(
                                  [
                                      ["📋 Menyu", "🛒 Savat"],
                                      ["⚙️ Sozlamalar"],
                                      ["💬 Izoh qoldirish"]
                                  ],
                                  resize_keyboard=True
                              ))
    return MAIN_MENU


def main_menu_select(update, context):
    text = update.message.text

    if text == "📋 Menyu":
        return food_menu(update, context)

    elif text == "🛒 Savat":
        return show_cart(update, context)

    elif text == "⚙️ Sozlamalar":
        return settings_menu(update, context)

    elif text == "💬 Izoh qoldirish":
        update.message.reply_text("Izoh yozish mumkin emas, profilaktikajarayonida !")
        return MAIN_MENU


def show_cart(update, context):
    cart = context.user_data.get("cart")

    if not cart:
        update.message.reply_text("Savat bo'sh")
        return MAIN_MENU

    text = "🛒 Savatingi:\n\n"
    total = 0

    for item in cart:
        summa = item['price'] * item['qty']
        total += summa
        text += f"{item['name']} x{item['qty']} - {summa} so'm\n"

    text += f"\nJami: {total} so'm"

    keyabord = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("Buyurtma berish ✅", callback_data="order_confirm"),
            InlineKeyboardButton("Bekor qilish ❌", callback_data="order_cancel"),
        ]
    ])

    update.message.reply_text(text, reply_markup=keyabord)
    return MAIN_MENU


def food_menu(update, context):
    update.message.reply_text(
        "Menyulardan birini tanlang: ",
        reply_markup=ReplyKeyboardMarkup(
            [
                ["Lavashlar 🌯", "Burgerlar 🍔"],
                ['Shashliklar 🍡', 'Sushilar 🍣'],
                ['⬅️ Orqaga'],
            ],
            resize_keyboard=True
        )
    )
    return FOOD_MENU


def food_menu_select(update, context):
    text = update.message.text

    if text == "Lavashlar 🌯":
        products = db.get_products_by_category("lavash")

        if not products:
            update.message.reply_text("Lavashlar topilmadi!")
            return FOOD_MENU

        keyboard = [
            [
                InlineKeyboardButton(
                    product[1],
                    callback_data=f"product_{product[0]}"
                )
            ]
            for product in products
        ]

        update.message.reply_text(
            "Sizga kerakli mahsulotni tanlang:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return FOOD_MENU

    elif text == "Burgerlar 🍔":
        products = db.get_products_by_category("burger")

        keyboard = [
            [
                InlineKeyboardButton(
                    product[1],
                    callback_data=f"product_{product[0]}"
                )
            ]
            for product in products
        ]

        update.message.reply_text(
            "Burgerlardan birini tanlang:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

        return FOOD_MENU

    elif text == "Shashliklar 🍡":
        update.message.reply_text("Shashliklar bor bu yerda")
        return FOOD_MENU

    elif text == "Sushilar 🍣":
        update.message.reply_text("Sushilar bor bu yerda")
        return FOOD_MENU

    elif text == "⬅️ Orqaga":
        return main_menu(update, context)


def product_callback(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    old_msg_id = context.user_data.get("product-message_id")
    if old_msg_id:
        try:
            context.bot.delete_message(
                chat_id=query.message.chat_id,
                message_id=old_msg_id
            )
        except:
            pass

    product_id = int(query.data.split("_")[1])
    product = db.get_products(product_id)

    context.user_data['current_product'] = {
        "id": product[0],
        "name": product[1],
        "price": product[2],
        "desc": product[3],
        "image": product[4],
    }
    context.user_data['qty'] = 1

    msg = query.message.reply_photo(
        photo=open('Lavash.jpg', 'rb'),
        caption=(
            f"<b>{product[1]}</b>\n\n"
            f"Narxi: {product[2]} so'm\n"
            f"Miqdori: 1\n\n"
            f"{product[3]}"
        ),
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup([
            [
                InlineKeyboardButton("➖", callback_data="qty_minus"),
                InlineKeyboardButton("1", callback_data="noop"),
                InlineKeyboardButton("➕", callback_data="qty_plus"),
            ],
            [InlineKeyboardButton("Savatga qo''shish", callback_data="add_to_cart")],
        ])
    )
    context.user_data["product_mesage_id"] = msg.message_id


def send_product_card_first(query, context):
    product = context.user_data['current_product']
    qty = context.user_data['qty']

    keybaord = [
        [
            InlineKeyboardButton("➖", callback_data="qty_minus"),
            InlineKeyboardButton("1", callback_data="noop"),
            InlineKeyboardButton("➕", callback_data="qty_plus"),
        ],
        [InlineKeyboardButton("Savatga qo''shish", callback_data="add_to_cart")],
    ]

    caption = (
        f"<b>{product[1]}</b>\n\n"
        f"Narxi: {product[2]} so'm\n"
        f"Miqdori: {qty}\n\n"
        f"{product[3]}"
    ),

    query.message.reply_photo(
        photo=open("Lavash.jpg", 'rb'),
        caption=caption,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keybaord)
    )


def send_product_card_update(query, context):
    if not query.message.photo:
        return

    product = context.user_data.get("current_product")
    qty = context.user_data.get('qty', 1)

    if not product:
        return

    keybaord = [
        [
            InlineKeyboardButton("➖", callback_data="qty_minus"),
            InlineKeyboardButton("1", callback_data="noop"),
            InlineKeyboardButton("➕", callback_data="qty_plus"),
        ],
        [InlineKeyboardButton("Savatga qo''shish", callback_data="add_to_cart")],
    ]

    caption = (
        f"<b>{product[1]}</b>\n\n"
        f"Narxi: {product[2]} so'm\n"
        f"Miqdori: {qty}\n\n"
        f"{product[3]}"
    ),

    query.message.reply_photo(
        photo=open("Lavash.jpg", 'rb'),
        caption=caption,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keybaord)
    )


def cart_callback(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    product = context.user_data.get("current_product")

    if not product:
        query.message.reply_text("Mahsulot topilmadi.")
        return

    qty = context.user_data.get("qty", 1)

    if query.data == "qty_plus":
        qty += 1

    elif query.data == "qty_minus":
        if qty > 1:
            qty -= 1

    elif query.data == "add_to_cart":
        context.user_data.setdefault("cart", []).append({
            "id": product["id"],
            "name": product["name"],
            "price": product["price"],
            "qty": qty
        })

        query.message.reply_text("Mahsulot savatga qo‘shildi ✅")

    context.user_data["qty"] = qty

    keyboard = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("➖", callback_data="qty_minus"),
            InlineKeyboardButton(str(qty), callback_data="noop"),
            InlineKeyboardButton("➕", callback_data="qty_plus"),
        ],
        [
            InlineKeyboardButton(
                "Savatga qo‘shish",
                callback_data="add_to_cart"
            )
        ],
    ])

    query.edit_message_caption(
        caption=(
            f"<b>{product['name']}</b>\n\n"
            f"Narxi: {product['price']} so'm\n"
            f"Miqdori: {qty}\n"
            f"Jami: {product['price'] * qty} so'm\n\n"
            f"{product['desc']}"
        ),
        parse_mode="HTML",
        reply_markup=keyboard
    )


def settings_menu(update, context):
    update.message.reply_text("Ma'lumotlarni tahrirlash: ",
                              reply_markup=ReplyKeyboardMarkup(
                                  [
                                      ["✏️ Ism familya"],
                                      ['📞 Telefon raqam'],
                                      ['⬅️ Orqaga'],
                                  ],
                                  resize_keyboard=True
                              ))
    return SETTINGS_MENU


def settings_select(update, context):
    text = update.message.text

    if text == "✏️ Ism familya":
        update.message.reply_text("✏️ Yangi ism familyani kiriting: ")
        return EDIT_NAME

    elif text == "📞 Telefon raqam":
        update.message.reply_text("📞 Yangi raqamingini kiriting: ", reply_markup=ReplyKeyboardMarkup(
            [[KeyboardButton("Raqamni yuborish", request_contact=True)]],
            resize_keyboard=True
        ))
        return EDIR_PHONE

    elif text == "⬅️ Orqaga":
        return main_menu(update, context)


def edit_name(update, context):
    db.update_name(update.effective_user.id, update.message.text)
    update.message.reply_text("Ism Familya muvofaqiyatli o'zgartirildi ✅")
    return main_menu(update, context)


def edit_phone(update, context):
    db.update_phone(update.effective_user.id, update.message.contact.phone_number)
    update.message.reply_text("Telefon raqam muvofaqiyatli o'zgartirildi ✅")
    return main_menu(update, context)


def order_callback(update: Update, context: CallbackContext):
    query = update.callback_query
    query.answer()

    if query.data == "order_confirm":
        cart = context.user_data.get("cart", [])

        if not cart:
            query.message.reply_text("Savat bo'sh, mahulot qo'shmadingiz 🛒")
            return
        prices = []
        total = 0

        for item in cart:
            amount = item['price'] * item['qty']
            total += amount
            prices.append(
                LabeledPrice(
                    label=f"{item['name']} x{item['qty']}",
                    amount=amount * 100  # tiyinlarda
                )
            )

        context.bot.send_invoice(
            chat_id=query.message.chat_id,
            title="💸 Buyurtma uchun to'lov qilsim: ",
            description="Buyurtma qabulqilinishi uchun to'lovni malaga oshiring 🔄",
            payload="order_payment_payload",
            provider_token=PROVIDER_TOKEN,
            currency="UZS",
            prices=prices,
            start_parameter="food_order",
        )

    elif query.data == "order_cancel":
        context.user_data['cart'] = []
        query.message.delete()
        query.message.chat.send_message("Buyurma bekor qilindi ❌")


def precheckorder_callback(update: Update, context: CallbackContext):
    query = update.pre_checkout_query

    if query.invoice_payload != "order_payment_payload":
        query.answer(
            ok=False,
            error_message="Buyurtma ma’lumotlari noto‘g‘ri."
        )
        return

    query.answer(ok=True)


def successful_payment_callback(update: Update, context: CallbackContext):
    payment = update.message.successful_payment

    context.user_data["cart"] = []

    paid_amount = payment.total_amount // 100

    update.message.reply_text(
        "To‘lov muvaffaqiyatli amalga oshirildi ✅\n"
        f"To‘langan summa: {paid_amount:,} so‘m\n"
        "Buyurtma tayyorlanmoqda 📦"
    )


def main():
    db.crate_table()
    db.see_data()

    updater = Updater(TOKEN)
    dp = updater.dispatcher

    conv = ConversationHandler(
        entry_points=[CommandHandler("start", start)],
        states={
            NAME: [MessageHandler(Filters.text, get_name)],
            PHONE: [MessageHandler(Filters.contact, get_phone)],
            LOCATION: [MessageHandler(Filters.location, get_location)],

            MAIN_MENU: [MessageHandler(Filters.text, main_menu_select)],
            SETTINGS_MENU: [MessageHandler(Filters.text, settings_select)],
            FOOD_MENU: [MessageHandler(Filters.text, food_menu_select)],

            EDIT_NAME: [MessageHandler(Filters.text, edit_name)],
            EDIR_PHONE: [MessageHandler(Filters.contact, edit_phone)],
        },
        fallbacks=[],
    )

    dp.add_handler(CallbackQueryHandler(lambda u, c: u.callback_query.answer(), pattern="^noop$"))
    dp.add_handler(CallbackQueryHandler(product_callback, pattern='^product_'))
    dp.add_handler(CallbackQueryHandler(cart_callback, pattern="^(qty_|add_to_cart)"))
    dp.add_handler(CallbackQueryHandler(order_callback, pattern="^order_"))

    dp.add_handler(PreCheckoutQueryHandler(precheckorder_callback))
    dp.add_handler(MessageHandler(Filters.successful_payment, successful_payment_callback))

    dp.add_handler(conv)
    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
