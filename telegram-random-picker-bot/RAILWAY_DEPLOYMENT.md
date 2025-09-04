# 🚀 Deploy Telegram Random Picker Bot to Railway

This guide will help you deploy your Telegram bot to Railway for 24/7 hosting.

## 📋 Prerequisites

1. A Railway account (sign up at [railway.app](https://railway.app))
2. Your Telegram bot token
3. Git installed on your computer

## 🔧 Step-by-Step Deployment

### 1. Prepare Your Project

Your project is already configured with the necessary files:
- ✅ `Procfile` - Tells Railway how to run your bot
- ✅ `railway.json` - Railway configuration
- ✅ `requirements.txt` - Python dependencies
- ✅ `.env.example` - Environment variable template

### 2. Initialize Git Repository

```bash
cd C:\Users\rinse\CascadeProjects\telegram-random-picker-bot
git init
git add .
git commit -m "Initial commit - Telegram Random Picker Bot"
```

### 3. Deploy to Railway

**Option A: Using Railway CLI (Recommended)**

1. Install Railway CLI:
   ```bash
   npm install -g @railway/cli
   ```

2. Login to Railway:
   ```bash
   railway login
   ```

3. Deploy your project:
   ```bash
   railway deploy
   ```

**Option B: Using GitHub Integration**

1. Push your code to GitHub:
   ```bash
   git remote add origin https://github.com/yourusername/telegram-random-picker-bot.git
   git branch -M main
   git push -u origin main
   ```

2. Go to [railway.app](https://railway.app)
3. Click "New Project"
4. Select "Deploy from GitHub repo"
5. Choose your repository

### 4. Set Environment Variables

In your Railway dashboard:

1. Go to your project
2. Click on "Variables" tab
3. Add the following variable:
   - **Key**: `TELEGRAM_BOT_TOKEN`
   - **Value**: `your_actual_bot_token_here`

### 5. Deploy and Monitor

1. Railway will automatically build and deploy your bot
2. Check the "Deployments" tab for build status
3. View logs in the "Logs" tab to ensure it's running

## 🎯 Verification

Once deployed, your bot should:
- ✅ Show as "Running" in Railway dashboard
- ✅ Respond to `/start` command in Telegram
- ✅ Work 24/7 without your computer running

## 💰 Pricing

- Railway offers a generous free tier
- Perfect for small to medium Telegram bots
- Automatic scaling and monitoring included

## 🔧 Troubleshooting

### Bot Not Starting
- Check environment variables are set correctly
- Verify bot token is valid
- Check logs for error messages

### Build Failures
- Ensure all files are committed to git
- Check `requirements.txt` for typos
- Verify Python version compatibility

### Bot Not Responding
- Confirm bot is added to your Telegram group
- Check Railway logs for runtime errors
- Verify network connectivity

## 📝 Useful Railway Commands

```bash
# View logs
railway logs

# Open project in browser
railway open

# Check status
railway status

# Redeploy
railway up
```

## 🔄 Updates

To update your bot:
1. Make changes to your code
2. Commit and push to git
3. Railway will automatically redeploy

---

Your Telegram Random Picker Bot is now ready for 24/7 hosting on Railway! 🎉
