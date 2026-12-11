
import os
import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    BotCommand,
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
)

# WAMWENE INDUSTRY - DIAMOND RAY

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)

# Add movies you own or are licensed to distribute.
MOVIES = {
    "movie1": {
        "title": "The Last Kingdom",
        "price": 150,
        "description": "Adventure and action."
    },
    "movie2": {
        "title": "The Lost World",
        "price": 120,
        "description": "An exciting adventure."
    },
    "movie3": {
        "title": "Future Warriors",
        "price": 100,
        "description": "Science fiction and action."
    },
}


def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("💼 My Wallet", callback_data="wallet"),
            InlineKeyboardButton("🎬 Browse Movies", callback_data="movies"),
        ],
        [
            InlineKeyboardButton("🔍 Search Movies", callback_data="search"),
            InlineKeyboardButton("🛒 Cart", callback_data="cart"),
        ],
        [
            InlineKeyboardButton("🧾 My Purchases", callback_data="purchases"),
        ],
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    name = update.effective_user.first_name

    await update.message.reply_text(
        f"🎬 Welcome to Diamond Ray!\n\n"
        f"Hey {name}! 👋\n\n"
        "Your entertainment destination for movies and series.\n\n"
        "Choose an option below:",
        reply_markup=main_menu()
    )


async def movies(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = []

    for movie_id, movie in MOVIES.items():
        keyboard.append([
            InlineKeyboardButton(
                f"🎬 {movie['title']} - KSh {movie['price']}",
                callback_data=f"movie:{movie_id}"
            )
        ])

    keyboard.append([
        InlineKeyboardButton("🏠 Main Menu", callback_data="home")
    ])

    await update.message.reply_text(
        "🎬 AVAILABLE MOVIES\n\nChoose a movie:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def search(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.args:
        await update.message.reply_text(
            "🔍 Search for a movie.\n\n"
            "Example: /search kingdom"
        )
        return

    keyword = " ".join(context.args).lower()

    results = [
        (movie_id, movie)
        for movie_id, movie in MOVIES.items()
        if keyword in movie["title"].lower()
    ]

    if not results:
        await update.message.reply_text("❌ No matching movies found.")
        return

    keyboard = [
        [
            InlineKeyboardButton(
                f"🎬 {movie['title']} - KSh {movie['price']}",
                callback_data=f"movie:{movie_id}"
            )
        ]
        for movie_id, movie in results
    ]

    await update.message.reply_text(
        "🔍 SEARCH RESULTS:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def wallet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    balance = context.user_data.get("balance", 0)

    await update.message.reply_text(
        f"💼 YOUR WALLET\n\n"
        f"Balance: KSh {balance}\n\n"
        "Payment and wallet top-ups will be configured next."
    )


async def cart(update: Update, context: ContextTypes.DEFAULT_TYPE):
    items = context.user_data.get("cart", [])

    if not items:
        await update.message.reply_text("🛒 Your cart is empty.")
        return

    total = sum(MOVIES[item]["price"] for item in items)

    names = "\n".join(
        f"🎬 {MOVIES[item]['title']} - KSh {MOVIES[item]['price']}"
        for item in items
    )

    keyboard = [
        [InlineKeyboardButton("💳 Checkout", callback_data="checkout")],
        [InlineKeyboardButton("🏠 Main Menu", callback_data="home")]
    ]

    await update.message.reply_text(
        f"🛒 YOUR CART\n\n{names}\n\n"
        f"Total: KSh {total}",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


async def purchases(update: Update, context: ContextTypes.DEFAULT_TYPE):
    history = context.user_data.get("purchases", [])

    if not history:
        await update.message.reply_text(
            "🧾 You haven't made any purchases yet."
        )
        return

    await update.message.reply_text(
        "🧾 YOUR PURCHASES\n\n" + "\n".join(history)
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "💎 DIAMOND RAY HELP\n\n"
        "/start - Open main menu\n"
        "/movies - Browse movies\n"
        "/search - Search movies\n"
        "/wallet - Check wallet\n"
        "/cart - View cart\n"
        "/purchases - Purchase history\n"
        "/help - Help"
    )


async def buttons(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data == "home":
        await query.edit_message_text(
            "💎 DIAMOND RAY\n\nWelcome! Choose an option:",
            reply_markup=main_menu()
        )

    elif data == "movies":
        keyboard = [
            [
                InlineKeyboardButton(
                    f"🎬 {movie['title']} - KSh {movie['price']}",
                    callback_data=f"movie:{movie_id}"
                )
            ]
            for movie_id, movie in MOVIES.items()
        ]
        keyboard.append([
            InlineKeyboardButton("🏠 Main Menu", callback_data="home")
        ])

        await query.edit_message_text(
            "🎬 AVAILABLE MOVIES",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("movie:"):
        movie_id = data.split(":")[1]
        movie = MOVIES.get(movie_id)

        if not movie:
            await query.edit_message_text("Movie not found.")
            return

        keyboard = [
            [InlineKeyboardButton(
                "🛒 Add to Cart",
                callback_data=f"add:{movie_id}"
            )],
            [InlineKeyboardButton("⬅️ Back", callback_data="movies")]
        ]

        await query.edit_message_text(
            f"🎬 {movie['title']}\n\n"
            f"{movie['description']}\n\n"
            f"Price: KSh {movie['price']}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("add:"):
        movie_id = data.split(":")[1]

        if movie_id not in MOVIES:
            return

        context.user_data.setdefault("cart", []).append(movie_id)

        await query.edit_message_text(
            f"✅ {MOVIES[movie_id]['title']} added to your cart!\n\n"
            "Use /cart to view your cart."
        )

    elif data == "wallet":
        balance = context.user_data.get("balance", 0)
        await query.edit_message_text(
            f"💼 MY WALLET\n\nBalance: KSh {balance}\n\n"
            "Top-up functionality coming soon."
        )

    elif data == "cart":
        items = context.user_data.get("cart", [])
        total = sum(MOVIES[item]["price"] for item in items)

        if not items:
            await query.edit_message_text("🛒 Your cart is empty.")
        else:
            names = "\n".join(MOVIES[item]["title"] for item in items)
            keyboard = [[
                InlineKeyboardButton("💳 Checkout", callback_data="checkout")
            ]]
            keyboard.append([
                InlineKeyboardButton("🏠 Main Menu", callback_data="home")
            ])

            await query.edit_message_text(
                f"🛒 YOUR CART\n\n{names}\n\nTotal: KSh {total}",
                reply_markup=InlineKeyboardMarkup(keyboard)
            )

    elif data == "search":
        await query.edit_message_text(
            "🔍 To search, send a command like:\n\n"
            "/search kingdom\n\n"
            "Replace kingdom with your movie title."
        )

    elif data == "purchases":
        history = context.user_data.get("purchases", [])
        message = (
            "🧾 YOUR PURCHASES\n\n" + "\n".join(history)
            if history else
            "🧾 You haven't made any purchases yet."
        )
        await query.edit_message_text(message)

    elif data == "checkout":
        await query.edit_message_text(
            "💳 Checkout is not active yet.\n\n"
            "Payment integration will be added before accepting payments."
        )

async def myid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await update.message.reply_text(
        f"Your Telegram ID is: {user_id}"
        )
async def post_init(application):
    await application.bot.set_my_commands([
        BotCommand("start", "Open Diamond Ray"),
        BotCommand("movies", "Browse movies"),
        BotCommand("search", "Search movies"),
        BotCommand("wallet", "Check wallet"),
        BotCommand("cart", "View cart"),
        BotCommand("purchases", "Purchase history"),
        BotCommand("help", "Get help"),
    ])


def main():
    token = os.environ.get("BOT_TOKEN")

    if not token:
        raise RuntimeError("Please configure your BOT_TOKEN.")

    app = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
  app.add_handler(CommandHandler("myid", myid))  app.add_handler(CommandHandler("movies", movies))
    app.add_handler(CommandHandler("search", search))
    app.add_handler(CommandHandler("wallet", wallet))
    app.add_handler(CommandHandler("cart", cart))
    app.add_handler(CommandHandler("purchases", purchases))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CallbackQueryHandler(buttons))

    print("💎 Diamond Ray is running!")

    app.run_polling()


if __name__ == "__main__":
    main()
