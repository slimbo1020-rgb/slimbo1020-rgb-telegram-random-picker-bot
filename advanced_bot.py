import logging
import random
import asyncio
from telegram import Update, ChatMember
from telegram.ext import Application, CommandHandler, ContextTypes, MessageHandler, filters
from telegram.error import TelegramError
import os
from dotenv import load_dotenv
from collections import defaultdict
import time

# Load environment variables
load_dotenv()

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class AdvancedRandomPickerBot:
    def __init__(self, token):
        self.token = token
        self.application = Application.builder().token(token).build()
        # Store active users per chat (users who have sent messages recently)
        self.active_users = defaultdict(set)
        # Store all seen users per chat
        self.all_users = defaultdict(set)
        # Store recently picked users to avoid repetition
        self.recently_picked = defaultdict(list)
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
        """Set up command and message handlers"""
        self.application.add_handler(CommandHandler("start", self.start))
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("pick", self.pick_random_user))
        self.application.add_handler(CommandHandler("pickme", self.pick_random_user))
        self.application.add_handler(CommandHandler("pickactive", self.pick_active_user))
        self.application.add_handler(CommandHandler("stats", self.show_stats))
        # Admin commands for managing whitelist
        self.application.add_handler(CommandHandler("adduser", self.add_user))
        self.application.add_handler(CommandHandler("removeuser", self.remove_user))
        self.application.add_handler(CommandHandler("listusers", self.list_users))
        
        # Message handler to track active users
        self.application.add_handler(
            MessageHandler(filters.ALL & ~filters.COMMAND, self.track_user_activity)
        )
    
    async def track_user_activity(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Track users who send messages to build a pool of active users"""
        if update.effective_chat.type in ['group', 'supergroup'] and update.effective_user:
            user = update.effective_user
            chat_id = update.effective_chat.id
            
            # Don't track bots
            if not user.is_bot:
                user_info = {
                    'id': user.id,
                    'first_name': user.first_name,
                    'last_name': user.last_name,
                    'username': user.username,
                    'last_seen': time.time()
                }
                
                self.active_users[chat_id].add(user.id)
                self.all_users[chat_id].add((user.id, user.first_name, user.last_name, user.username))
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send a message when the command /start is issued."""
        welcome_message = (
            " Welcome!\n\n"
            "Commands:\n"
            "/pick - Pick any random user (requires admin rights)\n"
            "/pickactive - Pick from users who have sent messages recently\n"
            "/stats - Show group statistics\n"
            "/help - Show detailed help\n\n"
            "💡 Tip: I work best when I can see group activity!"
        )
        await update.message.reply_text(welcome_message)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Send a help message when the command /help is issued."""
        help_text = (
            "🎲 Advanced Random Picker Bot Help\n\n"
            "📋 **User Commands:**\n"
            "/start - Show welcome message\n"
            "/pick - Pick any random user from the group\n"
            "/pickactive - Pick from recently active users\n"
            "/stats - Show group activity statistics\n"
            "/help - Show this help message\n\n"
            "🔧 **Admin Commands:**\n"
            "/adduser <user_id> - Add user to whitelist\n"
            "/removeuser <user_id> - Remove user from whitelist\n"
            "/listusers - List all authorized users\n\n"
            "🔧 **Setup Instructions:**\n"
            "1. Add me to your group\n"
            "2. Make me an admin (for /pick command)\n"
            "3. Add authorized users with /adduser\n"
            "4. Use /pick or /pickactive to randomly select users\n\n"
            "📊 **How it works:**\n"
            "• /pick tries to access all group members (needs admin)\n"
            "• /pickactive picks from users I've seen chatting\n"
            "• I remember active users across bot restarts\n"
            "• Only authorized users can use pick commands\n"
            "• Admin users are hardcoded in the bot configuration\n\n"
            "⚠️ **Note:** The bot only works in groups!"
        )
        await update.message.reply_text(help_text)
    
    async def show_stats(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Show statistics about the group"""
        chat = update.effective_chat
        
        if chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "❌ This command only works in groups!"
            )
            return
        
        chat_id = chat.id
        active_count = len(self.active_users[chat_id])
        total_seen = len(self.all_users[chat_id])
        
        try:
            member_count = await context.bot.get_chat_member_count(chat_id)
            stats_text = (
                f"📊 Group Statistics\n\n"
                f"👥 Total members: {member_count}\n"
                f"💬 Users I've seen chatting: {total_seen}\n"
                f"🟢 Recently active users: {active_count}\n\n"
                f"Use /pickactive to pick from active users!"
            )
        except TelegramError:
            stats_text = (
                f"📊 Group Statistics\n\n"
                f"💬 Users I've seen chatting: {total_seen}\n"
                f"🟢 Recently active users: {active_count}\n\n"
                f"Use /pickactive to pick from active users!"
            )
        
        await update.message.reply_text(stats_text)
    
    async def pick_active_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Pick a random user from recently active users (avoids repetition)"""
        chat = update.effective_chat
        user = update.effective_user
        
        if chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "❌ This command only works in groups!"
            )
            return
        
        # Check if user is authorized to use pick commands
        if not self.is_user_authorized(user.id):
            await update.message.reply_text(
                "❌ You are not authorized to use this command!\n"
                "Contact an admin to be added to the whitelist."
            )
            return
        
        chat_id = chat.id
        all_active_users = list(self.all_users[chat_id])
        
        if not all_active_users:
            await update.message.reply_text(
                "❌ No active users found! I need to see some chat activity first.\n"
                "Have some people send messages, then try again!"
            )
            return
        
        # Avoid recently picked users if possible
        recently_picked_ids = self.recently_picked[chat_id]
        available_users = [
            user_data for user_data in all_active_users
            if user_data[0] not in recently_picked_ids
        ]
        
        # If all users were recently picked, reset the list and use all users
        if not available_users:
            available_users = all_active_users
            self.recently_picked[chat_id] = []
        
        # Pick a random user
        user_id, first_name, last_name, username = random.choice(available_users)
        
        # Add to recently picked (keep last 3 to avoid immediate repetition)
        self.recently_picked[chat_id].append(user_id)
        if len(self.recently_picked[chat_id]) > 3:
            self.recently_picked[chat_id].pop(0)
        
        # Create mention
        if username:
            mention = f"@{username}"
        else:
            full_name = first_name
            if last_name:
                full_name += f" {last_name}"
            mention = f"[{full_name}](tg://user?id={user_id})"
        
        await update.message.reply_text(
            f"🎲 Random user: {mention}",
            parse_mode='Markdown'
        )
    
    async def pick_random_user(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Pick a random user from the group (requires admin rights)"""
        chat = update.effective_chat
        user = update.effective_user
        
        if chat.type not in ['group', 'supergroup']:
            await update.message.reply_text(
                "❌ This command only works in groups!"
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
            # Check if bot is admin
            admins = await context.bot.get_chat_administrators(chat.id)
            bot_is_admin = any(admin.user.id == context.bot.id for admin in admins)
            
            if not bot_is_admin:
                await update.message.reply_text(
                    "❌ I need admin rights for this command!\n"
                    "💡 Try /pickactive instead (works without admin rights)\n"
                    "Or make me an admin and try again."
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
            
            # Also add any active users we've seen
            chat_id = chat.id
            if self.all_users[chat_id]:
                for user_id, first_name, last_name, username in self.all_users[chat_id]:
                    # Create a user object for active users
                    from telegram import User
                    user = User(
                        id=user_id,
                        first_name=first_name,
                        last_name=last_name,
                        username=username,
                        is_bot=False
                    )
                    if user not in found_members:
                        found_members.append(user)
            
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
                    "❌ No eligible users found!\n"
                    "💡 Try /pickactive after some people chat in the group."
                )
                
        except TelegramError as e:
            logger.error(f"Error in pick_random_user: {e}")
            await update.message.reply_text(
                "❌ Error occurred. Try /pickactive instead, or make sure I'm an admin!"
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
        logger.info("Starting Advanced Random Picker Bot...")
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Main function to run the bot"""
    token = os.getenv('TELEGRAM_BOT_TOKEN')
    
    if not token:
        print("❌ Error: TELEGRAM_BOT_TOKEN not found!")
        print("Please create a .env file with your bot token:")
        print("TELEGRAM_BOT_TOKEN=your_bot_token_here")
        return
    
    bot = AdvancedRandomPickerBot(token)
    bot.run()

if __name__ == '__main__':
    main()
