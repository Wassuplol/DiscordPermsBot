# Discord Permission Management Bot

A personal Discord bot for managing server permissions with an interactive console interface. This bot is designed for single-user, personal server management only.

## Features

- Interactive console menu system
- Bulk role-to-channel permission management
- Pattern matching for roles/channels
- Permission copying between roles/channels
- Permission auditing and previews
- Safe operations with confirmation
- Data export/import for configurations

## Requirements

- Python 3.10+
- discord.py==2.6.4
- python-dotenv
- rich
- tqdm

## Setup

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set your bot token in the `.env` file:
   ```
   DISCORD_TOKEN=your_discord_bot_token_here
   ```

3. Run the bot:
   ```bash
   python permission_bot.py
   ```

## Usage

The bot provides an interactive menu system:

1. **Select Server** - Choose which Discord server to manage
2. **Manage Permissions** - Various permission management options:
   - Bulk Role-to-Channel Permissions
   - Pattern Matching Permissions
   - Copy Permissions
   - Set Individual Permissions
3. **Export Configuration** - Save current permissions to a JSON file
4. **Import Configuration** - Load permissions from a JSON file
5. **Permission Audit** - View current permissions for roles and channels
6. **Exit** - Shut down the bot

## Important Notes

- This bot is designed for personal use only
- All operations show previews before applying changes
- The bot logs to `permission_bot.log` for debugging
- Store your bot token securely and never share it

## Discord Bot Setup

1. Go to the [Discord Developer Portal](https://discord.com/developers/applications)
2. Create a new application and bot
3. Copy the bot token and add it to your `.env` file
4. Invite the bot to your server using this OAuth2 URL with Administrator permissions:
   ```
   https://discord.com/oauth2/authorize?client_id=1442478149450334209&permissions=8&integration_type=0&scope=bot
   ```

## Permissions Supported

The bot supports all current Discord permissions as of 2025, including:
- General Server Permissions
- Text/Video Channel Permissions
- Voice Channel Permissions
- Stage Channel Permissions
- Thread Permissions
- Newer permissions like BYPASS_SLOWMODE

## Security

- Never log or display bot tokens
- Uses .env file for secure token management
- Operations require confirmation before execution
- Rate limit handling built-in

## Troubleshooting

- Make sure your bot has the necessary permissions in your server
- Check `permission_bot.log` for error details
- Ensure all required dependencies are installed