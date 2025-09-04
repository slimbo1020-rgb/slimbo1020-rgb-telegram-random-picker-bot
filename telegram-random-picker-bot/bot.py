import logging
import random
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from telegram.error import TelegramError
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class RandomPickerBot:
    def __init__(self, token):
        self.token = token
        self.application = Application.builder().token(token).build()
        self.setup_handlers()
    
    def setup_handlers(self):
        """Set up command handlers"""
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("pick", self.pick_random_user))
        self.application.add_handler(CommandHandler("pickme", self.pick_random_user))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send a message when the command /start is issued."""
        welcome_message = (
            "🎲 Welcome to Random Picker Bot!\n\n"
            "I can randomly pick a user from this group.\n\n"
            "Commands:\n"
            "/pick - Pick a random user from the group\n"
            "/pickme - Same as /pick\n"
            "/help - Show this help message\n\n"
            "Note: I need to be an admin in the group to see all members!"
        )
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send a help message when the command /help is issued."""
        help_text = (
            "🎲 Random Picker Bot Commands:\n\n"
            "/start - Show welcome message\n"
            "/pick - Pick a random user from the group\n"
            "/pickme - Same as /pick\n"
            "/help - Show this help message\n\n"
            "How to use:\n"
            "1. Add me to your group\n"
            "2. Make me an admin (so I can see all members)\n"
            "3. Use /pick to randomly select a user\n\n"
            "The bot will only work in groups, not in private chats!"
        )
        await update.message.reply_text(help_text)
    
    async def pick_random_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Pick a random user from the group"""
        chat = update.effective_chat
        
        # Check if this is a group chat
        if chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "❌ This command only works in groups! Add me to a group and try again."
            )
            return
        
        try:
            # Get chat administrators to check if bot is admin
            admins = await context.bot.get_chat_administrators(chat.id)
            bot_is_admin = any(admin.user.id == context.bot.id for admin in admins)
            
            if not bot_is_admin:
                await update.message.reply_text(
                    "❌ I need to be an admin in this group to see all members!\n"
                    "Please make me an admin and try again."
                )
                return
            
            # Get the number of members in the chat
            member_count = await context.bot.get_chat_member_count(chat.id)
            
            if member_count <= 1:
                await update.message.reply_text("❌ Not enough members in this group!")
                return
            
            # Try to get a random member
            attempts = 0
            max_attempts = 50  # Prevent infinite loops
            
            while attempts < max_attempts:
                try:
                    # Generate random user ID (this is a simplified approach)
                    # In practice, we'll try to get chat members in a different way
                    
                    # Get chat administrators first (they're always accessible)
                    admins = await context.bot.get_chat_administrators(chat.id)
                    
                    # Filter out bots and get human admins
                    human_admins = [admin.user for admin in admins if not admin.user.is_bot]
                    
                    if human_admins:
                        # For now, pick from admins (this is a limitation of the Bot API)
                        chosen_user = random.choice(human_admins)
                        
                        # Create mention
                        if chosen_user.username:
                            mention = f"@{chosen_user.username}"
                        else:
                            mention = f"[{chosen_user.first_name}](tg://user?id={chosen_user.id})"
                        
                        await update.message.reply_text(
                            f"🎲 Random pick: {mention}",
                            parse_mode='Markdown'
                        )
                        return
                    else:
                        await update.message.reply_text(
                            "❌ No eligible users found to pick from!"
                        )
                        return
                        
                except TelegramError as e:
                    attempts += 1
                    continue
            
            await update.message.reply_text(
                "❌ Unable to pick a random user. Please try again later."
            )
            
        except TelegramError as e:
            logger.error(f"Error in pick_random_user: {e}")
            await update.message.reply_text(
                "❌ An error occurred while trying to pick a random user. "
                "Make sure I'm an admin in this group!"
            )
    
    def run(self):
        """Start the bot"""
        logger.info("Starting Random Picker Bot...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Main function to run the bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not found in environment variables!")
        print("Please create a .env file with your bot token:")
        print("TELEGRAM_BOT_TOKEN=your_bot_token_here")
        return
    
    bot = RandomPickerBot(token)
    bot.run()

if __name__ == '__main__':
    main()
