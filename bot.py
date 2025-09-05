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
        # Whitelist of user IDs who can use /pick commands
        self.authorized_users = set()
        # Hardcoded admin user IDs who can manage the whitelist
        # Add your admin user IDs here
        self.admin_users = {
            7683141766,  # Admin user ID
            1068753396,  # Admin user ID
            7723526175,  # Admin user ID
        }
        self.setup_handlers()
    
    def is_user_authorized(self, user_id):
        """Check if user is authorized to use pick commands"""
        return user_id in self.authorized_users or user_id in self.admin_users
    
    def is_user_admin(self, user_id):
        """Check if user is an admin who can manage whitelist"""
        return user_id in self.admin_users
    
    def setup_handlers(self):
        """Set up command handlers"""
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("pick", self.pick_random_user))
        self.application.add_handler(CommandHandler("pickme", self.pick_random_user))
        # Admin commands for managing whitelist
        self.application.add_handler(CommandHandler("adduser", self.add_user))
        self.application.add_handler(CommandHandler("removeuser", self.remove_user))
        self.application.add_handler(CommandHandler("listusers", self.list_users))
    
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
            "**User Commands:**\n"
            "/start - Show welcome message\n"
            "/pick - Pick a random user from the group\n"
            "/pickme - Same as /pick\n"
            "/help - Show this help message\n\n"
            "**Admin Commands:**\n"
            "/adduser <user_id> - Add user to whitelist\n"
            "/removeuser <user_id> - Remove user from whitelist\n"
            "/listusers - List all authorized users\n\n"
            "**How to use:**\n"
            "1. Add me to your group\n"
            "2. Make me an admin (so I can see all members)\n"
            "3. Add authorized users with /adduser\n"
            "4. Use /pick to randomly select a user\n\n"
            "⚠️ Only authorized users can use /pick commands!\n"
            "🔧 Admin users are hardcoded in the bot configuration."
        )
        await update.message.reply_text(help_text)
    
    async def pick_random_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Pick a random user from the group"""
        chat = update.effective_chat
        user = update.effective_user
        
        # Check if this is a group chat
        if chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "❌ This command only works in groups! Add me to a group and try again."
            )
            return
        
        # Check if user is authorized to use pick commands
        if not self.is_user_authorized(user.id):
            await update.message.reply_text(
                "❌ You are not authorized to use this command!\n"
                "Contact an admin to be added to the whitelist."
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
            
            # Try to get a random member by attempting random user IDs
            attempts = 0
            max_attempts = 100  # Increased attempts for better coverage
            found_members = []
            
            # First, add all administrators (they're always accessible)
            human_admins = [admin.user for admin in admins if not admin.user.is_bot]
            found_members.extend(human_admins)
            
            # Try to find more members by checking random user IDs
            # This is a workaround since Telegram Bot API doesn't provide getChatMembers
            while attempts < max_attempts and len(found_members) < min(member_count, 50):
                try:
                    # Generate a random user ID to check
                    # User IDs are typically in a certain range, but this is not guaranteed
                    # We'll try a range that's likely to contain valid user IDs
                    random_user_id = random.randint(1, 2000000000)  # Typical Telegram user ID range
                    
                    # Try to get this user's info in the chat
                    member = await context.bot.get_chat_member(chat.id, random_user_id)
                    
                    # If we get here, the user exists in this chat
                    if (member.user and 
                        not member.user.is_bot and 
                        member.user not in found_members and
                        member.status in ['member', 'administrator', 'creator']):
                        found_members.append(member.user)
                        
                except TelegramError:
                    # User doesn't exist in this chat or other error
                    pass
                
                attempts += 1
            
            if found_members:
                # Pick a random member from those we found
                chosen_user = random.choice(found_members)
                
                # Create mention
                if chosen_user.username:
                    mention = f"@{chosen_user.username}"
                else:
                    mention = f"[{chosen_user.first_name}](tg://user?id={chosen_user.id})"
                
                await update.message.reply_text(
                    f"🎲 Random pick: {mention}\n"
                    f"📊 Found {len(found_members)} members to choose from",
                    parse_mode='Markdown'
                )
            else:
                await update.message.reply_text(
                    "❌ No eligible users found to pick from!"
                )
            
        except TelegramError as e:
            logger.error(f"Error in pick_random_user: {e}")
            await update.message.reply_text(
                "❌ An error occurred while trying to pick a random user. "
                "Make sure I'm an admin in this group!"
            )
    
    async def add_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Add a user to the whitelist (admin only)"""
        user = update.effective_user
        
        if not self.is_user_admin(user.id):
            await update.message.reply_text("❌ Only admins can manage the whitelist!")
            return
        
        if not context.args:
            await update.message.reply_text(
                "❌ Please provide a user ID or reply to a message!\n"
                "Usage: /adduser <user_id> or reply to a message with /adduser"
            )
            return
        
        try:
            if update.message.reply_to_message:
                # Add the user who sent the replied message
                target_user = update.message.reply_to_message.from_user
                user_id = target_user.id
                username = target_user.username or target_user.first_name
            else:
                # Add user by ID
                user_id = int(context.args[0])
                username = f"User {user_id}"
            
            self.authorized_users.add(user_id)
            await update.message.reply_text(
                f"✅ Added {username} (ID: {user_id}) to the whitelist!"
            )
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID! Please provide a valid number.")
        except Exception as e:
            await update.message.reply_text(f"❌ Error adding user: {str(e)}")
    
    async def remove_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Remove a user from the whitelist (admin only)"""
        user = update.effective_user
        
        if not self.is_user_admin(user.id):
            await update.message.reply_text("❌ Only admins can manage the whitelist!")
            return
        
        if not context.args:
            await update.message.reply_text(
                "❌ Please provide a user ID!\n"
                "Usage: /removeuser <user_id>"
            )
            return
        
        try:
            user_id = int(context.args[0])
            if user_id in self.authorized_users:
                self.authorized_users.remove(user_id)
                await update.message.reply_text(f"✅ Removed user {user_id} from the whitelist!")
            else:
                await update.message.reply_text(f"❌ User {user_id} is not in the whitelist!")
        except ValueError:
            await update.message.reply_text("❌ Invalid user ID! Please provide a valid number.")
    
    async def list_users(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """List all authorized users (admin only)"""
        user = update.effective_user
        
        if not self.is_user_admin(user.id):
            await update.message.reply_text("❌ Only admins can view the whitelist!")
            return
        
        if not self.authorized_users and not self.admin_users:
            await update.message.reply_text("📝 No users in the whitelist yet!")
            return
        
        message = "📝 **Authorized Users:**\n\n"
        
        if self.admin_users:
            message += "🔧 **Admins:**\n"
            for admin_id in self.admin_users:
                message += f"• {admin_id}\n"
            message += "\n"
        
        if self.authorized_users:
            message += "👥 **Regular Users:**\n"
            for user_id in self.authorized_users:
                message += f"• {user_id}\n"
        
        await update.message.reply_text(message, parse_mode='Markdown')
    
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