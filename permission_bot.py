#!/usr/bin/env python3
"""
Personal Discord Permission Management Bot
=========================================

This bot is designed for personal use to manage permissions on your Discord server.
It provides an interactive console interface to manage role and channel permissions.

Features:
- Interactive console menu system
- Bulk role-to-channel permission management
- Pattern matching for roles/channels
- Permission copying between roles/channels
- Permission auditing and previews
- Safe operations with confirmation
- Data export/import for configurations

Requirements:
- Python 3.10+
- discord.py==2.6.4
- python-dotenv
- rich
- tqdm

Setup:
1. Install dependencies: pip install -r requirements.txt
2. Set your bot token in .env file
3. Run the script: python permission_bot.py
"""

import asyncio
import json
import logging
import os
import re
from typing import Dict, List, Optional, Set, Tuple

import discord
from discord.ext import commands
from dotenv import load_dotenv
from rich.console import Console
from rich.prompt import Prompt, Confirm
from rich.table import Table
from tqdm import tqdm


# Load environment variables
load_dotenv()

# Setup logging
logging.basicConfig(
    filename='permission_bot.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

console = Console()

class PermissionManager:
    """Main class to handle Discord permission management operations."""
    
    def __init__(self, token: str):
        self.token = token
        self.bot = commands.Bot(
            command_prefix='!',
            intents=discord.Intents.all()
        )
        self.selected_guild = None
        self.permissions_list = self.get_all_permissions()
        
    def get_all_permissions(self) -> List[str]:
        """Get all available Discord permissions."""
        # This is based on the current Discord permissions as of 2025
        permissions = [
            'create_instant_invite', 'kick_members', 'ban_members', 'administrator',
            'manage_channels', 'manage_guild', 'add_reactions', 'view_audit_log',
            'priority_speaker', 'stream', 'view_channel', 'send_messages',
            'send_tts_messages', 'manage_messages', 'embed_links', 'attach_files',
            'read_message_history', 'mention_everyone', 'use_external_emojis',
            'view_guild_insights', 'connect', 'speak', 'mute_members', 'deafen_members',
            'move_members', 'use_vad', 'change_nickname', 'manage_nicknames',
            'manage_roles', 'manage_webhooks', 'manage_emojis_and_stickers',
            'use_application_commands', 'request_to_speak', 'manage_events',
            'manage_threads', 'create_public_threads', 'create_private_threads',
            'use_external_stickers', 'send_messages_in_threads', 'use_embedded_activities',
            'moderate_members', 'view_creator_monetization_analytics', 'use_soundboard',
            'send_voice_messages', 'set_voice_channel_status', 'use_external_sounds',
            'bypass_slowmode'
        ]
        return permissions
    
    async def run(self):
        """Start the bot and run the interactive menu."""
        try:
            await self.bot.start(self.token)
        except KeyboardInterrupt:
            console.print("[red]Bot stopped by user.[/red]")
        except Exception as e:
            console.print(f"[red]Error starting bot: {e}[/red]")
    
    @commands.Cog.listener()
    async def on_ready(self):
        """Handle bot ready event."""
        console.print(f"[green]Bot is ready! Logged in as {self.bot.user}[/green]")
        await self.main_menu()
    
    async def main_menu(self):
        """Display the main menu and handle user choices."""
        while True:
            console.print("\n[bold]Discord Permission Management Bot[/bold]")
            console.print("=====================================")
            console.print("1. Select Server")
            console.print("2. Manage Permissions")
            console.print("3. Export Configuration")
            console.print("4. Import Configuration")
            console.print("5. Permission Audit")
            console.print("6. Exit")
            
            choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5", "6"])
            
            if choice == "1":
                await self.select_server()
            elif choice == "2":
                if self.selected_guild:
                    await self.manage_permissions_menu()
                else:
                    console.print("[red]Please select a server first![/red]")
            elif choice == "3":
                await self.export_config()
            elif choice == "4":
                await self.import_config()
            elif choice == "5":
                if self.selected_guild:
                    await self.audit_permissions()
                else:
                    console.print("[red]Please select a server first![/red]")
            elif choice == "6":
                console.print("[green]Shutting down bot...[/green]")
                await self.bot.close()
                break
    
    async def select_server(self):
        """Display list of servers and let user select one."""
        guilds = self.bot.guilds
        if not guilds:
            console.print("[red]No servers found![/red]")
            return
        
        console.print("\n[bold]Available Servers:[/bold]")
        for i, guild in enumerate(guilds, 1):
            console.print(f"{i}. {guild.name}")
        
        while True:
            try:
                choice = int(Prompt.ask(f"Select server (1-{len(guilds)})"))
                if 1 <= choice <= len(guilds):
                    self.selected_guild = guilds[choice - 1]
                    console.print(f"[green]Selected server: {self.selected_guild.name}[/green]")
                    break
                else:
                    console.print(f"[red]Please enter a number between 1 and {len(guilds)}[/red]")
            except ValueError:
                console.print("[red]Please enter a valid number[/red]")
    
    async def manage_permissions_menu(self):
        """Display permission management options."""
        while True:
            console.print(f"\n[bold]Managing Permissions for: {self.selected_guild.name}[/bold]")
            console.print("1. Bulk Role-to-Channel Permissions")
            console.print("2. Pattern Matching Permissions")
            console.print("3. Copy Permissions")
            console.print("4. Set Individual Permissions")
            console.print("5. Back to Main Menu")
            
            choice = Prompt.ask("Select an option", choices=["1", "2", "3", "4", "5"])
            
            if choice == "1":
                await self.bulk_role_to_channel_permissions()
            elif choice == "2":
                await self.pattern_matching_permissions()
            elif choice == "3":
                await self.copy_permissions()
            elif choice == "4":
                await self.set_individual_permissions()
            elif choice == "5":
                break
    
    async def bulk_role_to_channel_permissions(self):
        """Apply specific permissions from one role to multiple channels/categories."""
        # Get role
        roles = self.selected_guild.roles
        console.print("\n[bold]Available Roles:[/bold]")
        for i, role in enumerate(roles, 1):
            console.print(f"{i}. {role.name}")
        
        while True:
            try:
                role_choice = int(Prompt.ask(f"Select role (1-{len(roles)})"))
                if 1 <= role_choice <= len(roles):
                    selected_role = roles[role_choice - 1]
                    break
                else:
                    console.print(f"[red]Please enter a number between 1 and {len(roles)}[/red]")
            except ValueError:
                console.print("[red]Please enter a valid number[/red]")
        
        # Get channels
        channels = self.selected_guild.channels
        console.print("\n[bold]Available Channels:[/bold]")
        for i, channel in enumerate(channels, 1):
            console.print(f"{i}. {channel.name} ({channel.type})")
        
        # Let user select multiple channels
        channel_indices = Prompt.ask("Enter channel numbers (comma separated)").split(',')
        selected_channels = []
        
        for idx_str in channel_indices:
            try:
                idx = int(idx_str.strip()) - 1
                if 0 <= idx < len(channels):
                    selected_channels.append(channels[idx])
                else:
                    console.print(f"[red]Invalid channel number: {idx + 1}[/red]")
            except ValueError:
                console.print(f"[red]Invalid channel number: {idx_str.strip()}[/red]")
        
        if not selected_channels:
            console.print("[red]No valid channels selected![/red]")
            return
        
        # Get permissions to set
        permissions_to_set = await self.select_permissions()
        if not permissions_to_set:
            console.print("[red]No permissions selected![/red]")
            return
        
        # Show preview
        console.print("\n[bold]Preview of Changes:[/bold]")
        console.print(f"Role: {selected_role.name}")
        console.print("Channels:")
        for channel in selected_channels:
            console.print(f"  - {channel.name}")
        console.print("Permissions to set:")
        for perm in permissions_to_set:
            console.print(f"  - {perm}")
        
        if Confirm.ask("\nDo you want to apply these changes?"):
            await self.apply_permissions_to_channels(selected_role, selected_channels, permissions_to_set)
    
    async def pattern_matching_permissions(self):
        """Auto-match roles and channels by name patterns."""
        pattern = Prompt.ask("Enter pattern to match (e.g., 'mod-*' for roles matching 'mod-*' to channels matching 'mod-*')")
        
        # Find matching roles and channels
        matching_roles = [role for role in self.selected_guild.roles if re.match(pattern.replace('*', '.*'), role.name.lower())]
        matching_channels = [channel for channel in self.selected_guild.channels if re.match(pattern.replace('*', '.*'), channel.name.lower())]
        
        if not matching_roles:
            console.print(f"[red]No roles match pattern: {pattern}[/red]")
            return
        
        if not matching_channels:
            console.print(f"[red]No channels match pattern: {pattern}[/red]")
            return
        
        console.print(f"\n[bold]Matching Roles:[/bold]")
        for role in matching_roles:
            console.print(f"  - {role.name}")
        
        console.print(f"\n[bold]Matching Channels:[/bold]")
        for channel in matching_channels:
            console.print(f"  - {channel.name}")
        
        permissions_to_set = await self.select_permissions()
        if not permissions_to_set:
            console.print("[red]No permissions selected![/red]")
            return
        
        # Show preview
        console.print("\n[bold]Preview of Changes:[/bold]")
        console.print(f"Pattern: {pattern}")
        console.print("Roles to apply to all matching channels:")
        for role in matching_roles:
            console.print(f"  - {role.name}")
        console.print("Channels to apply permissions to:")
        for channel in matching_channels:
            console.print(f"  - {channel.name}")
        console.print("Permissions to set:")
        for perm in permissions_to_set:
            console.print(f"  - {perm}")
        
        if Confirm.ask("\nDo you want to apply these changes?"):
            # Apply permissions to all matching role-channel combinations
            for role in matching_roles:
                await self.apply_permissions_to_channels(role, matching_channels, permissions_to_set)
    
    async def copy_permissions(self):
        """Copy permissions from one role/channel to another."""
        console.print("\n[bold]Copy Permissions From:[/bold]")
        console.print("1. Role to Role")
        console.print("2. Channel to Channel")
        console.print("3. Role to Channel")
        console.print("4. Channel to Role")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3", "4"])
        
        if choice == "1":
            # Role to Role
            roles = self.selected_guild.roles
            
            console.print("\n[bold]Source Role:[/bold]")
            for i, role in enumerate(roles, 1):
                console.print(f"{i}. {role.name}")
            
            while True:
                try:
                    src_idx = int(Prompt.ask(f"Select source role (1-{len(roles)})"))
                    if 1 <= src_idx <= len(roles):
                        src_role = roles[src_idx - 1]
                        break
                    else:
                        console.print(f"[red]Please enter a number between 1 and {len(roles)}[/red]")
                except ValueError:
                    console.print("[red]Please enter a valid number[/red]")
            
            console.print("\n[bold]Destination Role:[/bold]")
            for i, role in enumerate(roles, 1):
                console.print(f"{i}. {role.name}")
            
            while True:
                try:
                    dest_idx = int(Prompt.ask(f"Select destination role (1-{len(roles)})"))
                    if 1 <= dest_idx <= len(roles):
                        dest_role = roles[dest_idx - 1]
                        break
                    else:
                        console.print(f"[red]Please enter a number between 1 and {len(roles)}[/red]")
                except ValueError:
                    console.print("[red]Please enter a valid number[/red]")
            
            # Copy permissions
            console.print(f"\n[bold]Preview:[/bold]")
            console.print(f"Copying permissions from {src_role.name} to {dest_role.name}")
            
            if Confirm.ask("\nDo you want to copy permissions?"):
                # For role-to-role, we need to copy the role's permissions
                try:
                    await dest_role.edit(permissions=src_role.permissions)
                    console.print(f"[green]Successfully copied permissions from {src_role.name} to {dest_role.name}[/green]")
                except Exception as e:
                    console.print(f"[red]Error copying permissions: {e}[/red]")
        
        elif choice == "2":
            # Channel to Channel
            channels = self.selected_guild.channels
            
            console.print("\n[bold]Source Channel:[/bold]")
            for i, channel in enumerate(channels, 1):
                console.print(f"{i}. {channel.name}")
            
            while True:
                try:
                    src_idx = int(Prompt.ask(f"Select source channel (1-{len(channels)})"))
                    if 1 <= src_idx <= len(channels):
                        src_channel = channels[src_idx - 1]
                        break
                    else:
                        console.print(f"[red]Please enter a number between 1 and {len(channels)}[/red]")
                except ValueError:
                    console.print("[red]Please enter a valid number[/red]")
            
            console.print("\n[bold]Destination Channel:[/bold]")
            for i, channel in enumerate(channels, 1):
                console.print(f"{i}. {channel.name}")
            
            while True:
                try:
                    dest_idx = int(Prompt.ask(f"Select destination channel (1-{len(channels)})"))
                    if 1 <= dest_idx <= len(channels):
                        dest_channel = channels[dest_idx - 1]
                        break
                    else:
                        console.print(f"[red]Please enter a number between 1 and {len(channels)}[/red]")
                except ValueError:
                    console.print("[red]Please enter a valid number[/red]")
            
            # Copy overwrites
            console.print(f"\n[bold]Preview:[/bold]")
            console.print(f"Copying permissions from {src_channel.name} to {dest_channel.name}")
            
            if Confirm.ask("\nDo you want to copy permissions?"):
                try:
                    # Copy permission overwrites
                    for overwrite in src_channel.overwrites:
                        await dest_channel.set_permissions(overwrite, overwrite=src_channel.overwrites[overwrite])
                    console.print(f"[green]Successfully copied permissions from {src_channel.name} to {dest_channel.name}[/green]")
                except Exception as e:
                    console.print(f"[red]Error copying permissions: {e}[/red]")
        
        elif choice == "3":
            # Role to Channel
            roles = self.selected_guild.roles
            channels = self.selected_guild.channels
            
            console.print("\n[bold]Source Role:[/bold]")
            for i, role in enumerate(roles, 1):
                console.print(f"{i}. {role.name}")
            
            while True:
                try:
                    src_idx = int(Prompt.ask(f"Select source role (1-{len(roles)})"))
                    if 1 <= src_idx <= len(roles):
                        src_role = roles[src_idx - 1]
                        break
                    else:
                        console.print(f"[red]Please enter a number between 1 and {len(roles)}[/red]")
                except ValueError:
                    console.print("[red]Please enter a valid number[/red]")
            
            console.print("\n[bold]Destination Channel:[/bold]")
            for i, channel in enumerate(channels, 1):
                console.print(f"{i}. {channel.name}")
            
            while True:
                try:
                    dest_idx = int(Prompt.ask(f"Select destination channel (1-{len(channels)})"))
                    if 1 <= dest_idx <= len(channels):
                        dest_channel = channels[dest_idx - 1]
                        break
                    else:
                        console.print(f"[red]Please enter a number between 1 and {len(channels)}[/red]")
                except ValueError:
                    console.print("[red]Please enter a valid number[/red]")
            
            permissions_to_copy = await self.select_permissions()
            if not permissions_to_copy:
                console.print("[red]No permissions selected![/red]")
                return
            
            console.print(f"\n[bold]Preview:[/bold]")
            console.print(f"Setting permissions for role {src_role.name} in channel {dest_channel.name}")
            for perm in permissions_to_copy:
                console.print(f"  - {perm}")
            
            if Confirm.ask("\nDo you want to set these permissions?"):
                try:
                    # Create permissions object
                    perms_obj = discord.Permissions()
                    for perm in permissions_to_copy:
                        setattr(perms_obj, perm, True)
                    
                    await dest_channel.set_permissions(src_role, overwrite=perms_obj)
                    console.print(f"[green]Successfully set permissions for {src_role.name} in {dest_channel.name}[/green]")
                except Exception as e:
                    console.print(f"[red]Error setting permissions: {e}[/red]")
        
        elif choice == "4":
            # Channel to Role - This is not a standard operation, so we'll skip for now
            console.print("[yellow]Channel to Role permissions is not a standard operation.[/yellow]")
    
    async def set_individual_permissions(self):
        """Set permissions for a single role in a single channel."""
        roles = self.selected_guild.roles
        channels = self.selected_guild.channels
        
        console.print("\n[bold]Select Role:[/bold]")
        for i, role in enumerate(roles, 1):
            console.print(f"{i}. {role.name}")
        
        while True:
            try:
                role_choice = int(Prompt.ask(f"Select role (1-{len(roles)})"))
                if 1 <= role_choice <= len(roles):
                    selected_role = roles[role_choice - 1]
                    break
                else:
                    console.print(f"[red]Please enter a number between 1 and {len(roles)}[/red]")
            except ValueError:
                console.print("[red]Please enter a valid number[/red]")
        
        console.print("\n[bold]Select Channel:[/bold]")
        for i, channel in enumerate(channels, 1):
            console.print(f"{i}. {channel.name} ({channel.type})")
        
        while True:
            try:
                channel_choice = int(Prompt.ask(f"Select channel (1-{len(channels)})"))
                if 1 <= channel_choice <= len(channels):
                    selected_channel = channels[channel_choice - 1]
                    break
                else:
                    console.print(f"[red]Please enter a number between 1 and {len(channels)}[/red]")
            except ValueError:
                console.print("[red]Please enter a valid number[/red]")
        
        permissions_to_set = await self.select_permissions()
        if not permissions_to_set:
            console.print("[red]No permissions selected![/red]")
            return
        
        console.print(f"\n[bold]Preview:[/bold]")
        console.print(f"Setting permissions for role {selected_role.name} in channel {selected_channel.name}")
        for perm in permissions_to_set:
            console.print(f"  - {perm}")
        
        if Confirm.ask("\nDo you want to set these permissions?"):
            try:
                # Create permissions object
                perms_obj = discord.Permissions()
                for perm in permissions_to_set:
                    setattr(perms_obj, perm, True)
                
                await selected_channel.set_permissions(selected_role, overwrite=perms_obj)
                console.print(f"[green]Successfully set permissions for {selected_role.name} in {selected_channel.name}[/green]")
            except Exception as e:
                console.print(f"[red]Error setting permissions: {e}[/red]")
    
    async def select_permissions(self) -> List[str]:
        """Allow user to select permissions to apply."""
        console.print("\n[bold]Available Permissions:[/bold]")
        for i, perm in enumerate(self.permissions_list, 1):
            console.print(f"{i}. {perm}")
        
        console.print("\nSelect permissions to apply (comma separated numbers, or 'all' for all permissions):")
        choice = Prompt.ask("Your choice")
        
        if choice.lower() == 'all':
            return self.permissions_list.copy()
        
        selected_perms = []
        try:
            indices = [int(x.strip()) - 1 for x in choice.split(',')]
            for idx in indices:
                if 0 <= idx < len(self.permissions_list):
                    selected_perms.append(self.permissions_list[idx])
                else:
                    console.print(f"[red]Invalid permission index: {idx + 1}[/red]")
        except ValueError:
            console.print("[red]Invalid input format![/red]")
        
        return selected_perms
    
    async def apply_permissions_to_channels(self, role: discord.Role, channels: List[discord.abc.GuildChannel], permissions: List[str]):
        """Apply permissions to multiple channels for a role."""
        console.print(f"\nApplying permissions to {len(channels)} channels...")
        
        success_count = 0
        fail_count = 0
        
        for channel in tqdm(channels, desc="Processing channels"):
            try:
                # Create permissions object
                perms_obj = discord.Permissions()
                for perm in permissions:
                    setattr(perms_obj, perm, True)
                
                await channel.set_permissions(role, overwrite=perms_obj)
                success_count += 1
            except Exception as e:
                console.print(f"[red]Error setting permissions for {channel.name}: {e}[/red]")
                fail_count += 1
        
        console.print(f"\n[green]Completed! Success: {success_count}, Failed: {fail_count}[/green]")
    
    async def export_config(self):
        """Export current permission configuration to JSON."""
        filename = Prompt.ask("Enter filename for export (e.g., config.json)")
        
        if not filename.endswith('.json'):
            filename += '.json'
        
        config = {
            'guild_id': self.selected_guild.id,
            'guild_name': self.selected_guild.name,
            'roles': {},
            'channels': {}
        }
        
        # Export role permissions
        for role in self.selected_guild.roles:
            config['roles'][role.id] = {
                'name': role.name,
                'permissions': role.permissions.value
            }
        
        # Export channel permissions
        for channel in self.selected_guild.channels:
            overwrites = {}
            for target, overwrite in channel.overwrites.items():
                overwrites[str(target.id)] = {
                    'type': 'role' if isinstance(target, discord.Role) else 'member',
                    'allow': overwrite.pair()[0].value,
                    'deny': overwrite.pair()[1].value
                }
            config['channels'][channel.id] = {
                'name': channel.name,
                'type': str(channel.type),
                'overwrites': overwrites
            }
        
        with open(filename, 'w') as f:
            json.dump(config, f, indent=2)
        
        console.print(f"[green]Configuration exported to {filename}[/green]")
    
    async def import_config(self):
        """Import permission configuration from JSON."""
        filename = Prompt.ask("Enter filename to import (e.g., config.json)")
        
        try:
            with open(filename, 'r') as f:
                config = json.load(f)
        except FileNotFoundError:
            console.print(f"[red]File {filename} not found![/red]")
            return
        except json.JSONDecodeError:
            console.print(f"[red]Invalid JSON in file {filename}![/red]")
            return
        
        console.print(f"[yellow]Importing configuration for guild: {config['guild_name']}[/yellow]")
        
        if str(self.selected_guild.id) != str(config['guild_id']):
            if not Confirm.ask("Config is for a different guild. Continue anyway?"):
                return
        
        # Apply role permissions
        for role_id, role_data in config['roles'].items():
            role = self.selected_guild.get_role(int(role_id))
            if role:
                perms = discord.Permissions(role_data['permissions'])
                try:
                    await role.edit(permissions=perms)
                    console.print(f"[green]Updated permissions for role: {role.name}[/green]")
                except Exception as e:
                    console.print(f"[red]Error updating role {role.name}: {e}[/red]")
        
        # Apply channel permissions
        for channel_id, channel_data in config['channels'].items():
            channel = self.selected_guild.get_channel(int(channel_id))
            if channel:
                for target_id, overwrite_data in channel_data['overwrites'].items():
                    target = None
                    if overwrite_data['type'] == 'role':
                        target = self.selected_guild.get_role(int(target_id))
                    else:
                        target = self.selected_guild.get_member(int(target_id))
                    
                    if target:
                        try:
                            allow_perms = discord.Permissions(overwrite_data['allow'])
                            deny_perms = discord.Permissions(overwrite_data['deny'])
                            
                            await channel.set_permissions(target, overwrite=allow_perms)
                            console.print(f"[green]Updated permissions for {target.name} in {channel.name}[/green]")
                        except Exception as e:
                            console.print(f"[red]Error updating permissions for {target.name} in {channel.name}: {e}[/red]")
        
        console.print("[green]Configuration import completed![/green]")
    
    async def audit_permissions(self):
        """Show current permissions for roles and channels."""
        console.print("\n[bold]Permission Audit[/bold]")
        console.print("1. Audit Roles")
        console.print("2. Audit Channels")
        console.print("3. Back")
        
        choice = Prompt.ask("Select option", choices=["1", "2", "3"])
        
        if choice == "1":
            await self.audit_roles()
        elif choice == "2":
            await self.audit_channels()
        elif choice == "3":
            return
    
    async def audit_roles(self):
        """Display permissions for all roles."""
        console.print(f"\n[bold]Roles in {self.selected_guild.name}:[/bold]")
        
        table = Table(show_header=True, header_style="bold magenta")
        table.add_column("Role Name")
        table.add_column("Permissions")
        
        for role in self.selected_guild.roles:
            perms_list = []
            for perm_name in self.permissions_list:
                if getattr(role.permissions, perm_name, False):
                    perms_list.append(perm_name)
            
            perms_str = ", ".join(perms_list) if perms_list else "None"
            table.add_row(role.name, perms_str)
        
        console.print(table)
    
    async def audit_channels(self):
        """Display permissions for all channels."""
        console.print(f"\n[bold]Channels in {self.selected_guild.name}:[/bold]")
        
        for channel in self.selected_guild.channels:
            console.print(f"\n[bold]{channel.name} ({channel.type}):[/bold]")
            
            if channel.overwrites:
                table = Table(show_header=True, header_style="bold magenta")
                table.add_column("Target")
                table.add_column("Permissions")
                
                for target, overwrite in channel.overwrites.items():
                    perms_list = []
                    allow, deny = overwrite.pair()
                    
                    # Show allowed permissions
                    for perm_name in self.permissions_list:
                        if getattr(allow, perm_name, False):
                            perms_list.append(f"+{perm_name}")
                        if getattr(deny, perm_name, False):
                            perms_list.append(f"-{perm_name}")
                    
                    perms_str = ", ".join(perms_list) if perms_list else "None"
                    table.add_row(str(target), perms_str)
                
                console.print(table)
            else:
                console.print("  No specific permissions set (inherits from parent/cateogry)")


async def main():
    """Main function to run the permission manager."""
    token = os.getenv('DISCORD_TOKEN')
    if not token:
        console.print("[red]Error: DISCORD_TOKEN not found in .env file![/red]")
        return
    
    manager = PermissionManager(token)
    await manager.run()


if __name__ == "__main__":
    asyncio.run(main())