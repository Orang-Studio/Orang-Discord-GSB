import discord
from discord.ext import tasks
import threading
import sys
import os
import asyncio
from dotenv import load_dotenv
import argparse
import json
from colorama import init, Fore, Style
import logging
init(autoreset=True)
logging.getLogger('discord').setLevel(logging.ERROR)
logging.getLogger('discord.client').setLevel(logging.ERROR)
logging.getLogger('discord.gateway').setLevel(logging.ERROR)
load_dotenv()

BANNER = f"""
{Fore.YELLOW} ▗▄▖  ▄▄▄ ▗▞▀▜▌▄▄▄▄   ▗▄▄▄  ▗▄▄▖  ▗▄▄▖{Style.RESET_ALL}
{Fore.YELLOW}▐▌ ▐▌█    ▝▚▄▟▌█   █  ▐▌  █ ▐▌ ▐▌▐▌   {Style.RESET_ALL}
{Fore.YELLOW}▐▌ ▐▌█         █   █  ▐▌  █ ▐▛▀▚▖ ▝▀▚▖{Style.RESET_ALL}
{Fore.YELLOW}▝▚▄▞▘              ▗▄▖▐▙▄▄▀ ▐▙▄▞▘▗▄▄▞▘{Style.RESET_ALL}
{Fore.YELLOW}                  ▐▌ ▐▌               {Style.RESET_ALL}
{Fore.YELLOW}                   ▝▀▜▌               {Style.RESET_ALL}
{Fore.YELLOW}                  ▐▙▄▞▘               {Style.RESET_ALL}
"""
class ServerChecker:
    def __init__(self, name, host, port, enabled=True, check_mode='network', process_name=None):
        self.name = name
        self.host = host
        self.port = port
        self.enabled = enabled
        self.check_mode = check_mode
        self.process_name = process_name
    async def check_online(self):
        if self.check_mode == 'process':
            try:
                import psutil
                for proc in psutil.process_iter(['pid', 'name']):
                    if proc.info['name'] == self.process_name:
                        return True
                return False
            except Exception as e:
                print(f"Error checking process {self.name}: {e}")
                return False
        elif self.check_mode == 'network':
            try:
                import a2s
                await a2s.ainfo((self.host, self.port))
                return True
            except Exception as e:
                print(f"Error checking {self.name}: {e}")
                return False
        else:
            print(f"Unsupported check mode: {self.check_mode}")
            return False
class OrangDBS(discord.Client):
    def __init__(self, servers, textmode=False, no_cli=False):
        super().__init__(intents=discord.Intents.default())
        self.servers = servers
        self.textmode = textmode
        self.no_cli = no_cli
        self.cli_started = False
        self.last_status_text = None
    async def on_ready(self):
        print(f'logged in as {self.user}')
        if self.textmode:
            print(BANNER)
            print(f"{Fore.YELLOW}text mode active - status updates will be displayed{Style.RESET_ALL}")
        if not self.check_servers.is_running():
            self.check_servers.start()
        if not self.cli_started and not self.textmode and not self.no_cli:
            self.cli_started = True
            cli_thread = threading.Thread(target=cli_loop, args=(self,), daemon=True)
            cli_thread.start()

    @tasks.loop(seconds=120)
    async def check_servers(self):
        online_servers = []
        for server in self.servers:
            if server.enabled:
                online = await server.check_online()
                if online:
                    online_servers.append(server)
        if online_servers:
            online_names = ", ".join(server.name for server in online_servers)
            status = f"Online and operational: {online_names}"
            await self.change_presence(activity=discord.Game(name=status))
            self.last_status_text = status
            if self.textmode:
                for server in online_servers:
                    print(f"{Fore.GREEN}[ONLINE]{Style.RESET_ALL} {server.name} ({server.host}:{server.port})")
        else:
            status = "No servers are online and operational"
            await self.change_presence(activity=discord.Game(name=status))
            self.last_status_text = status
            if self.textmode:
                print(f"{Fore.RED}[OFFLINE]{Style.RESET_ALL} No servers online")

def save_config(servers):
    config_file = 'config.json'
    data = [{"name": s.name, "host": s.host, "port": s.port, "enabled": s.enabled, "check_mode": s.check_mode, "process_name": s.process_name} for s in servers]
    with open(config_file, 'w') as f:
        json.dump(data, f, indent=4)
    print("Configuration saved.")
def cli_loop(bot):
    print(BANNER)
    print(f"{Fore.YELLOW}CLI started. Use menu navigation.{Style.RESET_ALL}")
    while True:
        try:
            print(f"\n{Fore.YELLOW}=== OrangDBS Configuration Menu ==={Style.RESET_ALL}")
            print("1. Enable/Disable servers")
            print("2. Add server")
            print("3. Remove server")
            print("4. Edit server")
            print("5. List servers")
            print("6. Show status")
            print("7. Save configuration")
            print("8. Switch check mode")
            print("9. Quit")
            choice = input(f"{Fore.GREEN}orangdbs>{Style.RESET_ALL} ").strip()
            if choice == "1":
                enable_disable_menu(bot)
            elif choice == "2":
                add_server_menu(bot)
            elif choice == "3":
                remove_server_menu(bot)
            elif choice == "4":
                edit_server_menu(bot)
            elif choice == "5":
                list_servers(bot)
            elif choice == "6":
                show_status(bot)
            elif choice == "7":
                save_config(bot.servers)
            elif choice == "8":
                switch_check_mode_menu(bot)
            elif choice == "9":
                save_config(bot.servers)
                print("Shutting down...")
                try:
                    future = asyncio.run_coroutine_threadsafe(bot.close(), bot.loop)
                    future.result(timeout=5)
                except Exception as e:
                    print(f"Error while closing bot: {e}")
                return
            else:
                print("Invalid choice. Please select 1-9.")
        except KeyboardInterrupt:
            save_config(bot.servers)
            print("\nShutting down...")
            try:
                future = asyncio.run_coroutine_threadsafe(bot.close(), bot.loop)
                future.result(timeout=5)
            except Exception as e:
                print(f"Error while closing bot: {e}")
            return
def enable_disable_menu(bot):
    print(f"\n{Fore.YELLOW}=== Enable/Disable Servers ==={Style.RESET_ALL}")
    servers = bot.servers
    if not servers:
        print("no servers configured.")
        return
    for i, s in enumerate(servers, 1):
        status = "enabled" if s.enabled else "disabled"
        print(f"{i}. {s.name}: {status}")
    choice = input(f"{Fore.GREEN}orangdbs>{Style.RESET_ALL} ").strip()
    if choice.lower() == 'b':
        return
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(servers):
            servers[idx].enabled = not servers[idx].enabled
            status = "enabled" if servers[idx].enabled else "disabled"
            print(f"{servers[idx].name} is now {status}")
        else:
            print("Invalid server number.")
    except ValueError:
        print("Invalid input.")
def add_server_menu(bot):
    print("\n=== Add Server ===")
    name = input("Server name: ").strip()
    if not name:
        print("Name cannot be empty.")
        return
    
    if any(s.name.lower() == name.lower() for s in bot.servers):
        print("Server with this name already exists.")
        return
    
    check_mode = input("Check mode (network/process): ").strip().lower()
    if check_mode not in ['network', 'process']:
        print("Invalid check mode. Must be 'network' or 'process'.")
        return
    host = None
    port = None
    process_name = None

    if check_mode == 'network':
        host = input("Host/IP: ").strip()
        if not host:
            print("Host cannot be empty.")
            return
        
        port_str = input("Port: ").strip()
        try:
            port = int(port_str)
        except ValueError:
            print("Invalid port number.")
            return
    elif check_mode == 'process':
        process_name = input("Process name: ").strip()
        if not process_name:
            print("Process name cannot be empty.")
            return
    bot.servers.append(ServerChecker(name, host, port, check_mode=check_mode, process_name=process_name))
    print(f"Added server {name}")
    save_config(bot.servers)

def remove_server_menu(bot):
    print(f"\n{Fore.YELLOW}=== Remove Server ==={Style.RESET_ALL}")
    servers = bot.servers
    if not servers:
        print("No servers configured.")
        return
    for i, s in enumerate(servers, 1):
        print(f"{i}. {s.name}")
    choice = input(f"{Fore.GREEN}orangdbs>{Style.RESET_ALL} Enter server number to remove (or 'b' to go back): ").strip()
    if choice.lower() == 'b':
        return
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(servers):
            removed = servers.pop(idx)
            print(f"Removed server {removed.name}")
            save_config(bot.servers)
        else:
            print("Invalid server number.")
    except ValueError:
        print("Invalid input.")

def edit_server_menu(bot):
    print("\n=== Edit Server ===")
    servers = bot.servers
    if not servers:
        print("No servers configured.")
        return
    for i, s in enumerate(servers, 1):
        print(f"{i}. {s.name}")
    choice = input("Enter server number to edit (or 'b' to go back): ").strip()
    if choice.lower() == 'b':
        return
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(servers):
            server = servers[idx]
            print(f"Editing {server.name}")
            print("1. Edit host")
            print("2. Edit port")
            print("3. Change check mode")
            edit_choice = input("Choose what to edit (1-3 or 'b' to go back): ").strip()
            
            if edit_choice == "1":
                if server.check_mode != 'network':
                    print("Host is only used for network checking.")
                    return
                new_host = input(f"Current host: {server.host}\nNew host: ").strip()
                if new_host:
                    server.host = new_host
                    print("Host updated.")
                    save_config(bot.servers)
                else:
                    print("Host cannot be empty.")
            elif edit_choice == "2":
                if server.check_mode != 'network':
                    print("Port is only used for network checking.")
                    return
                new_port_str = input(f"Current port: {server.port}\nNew port: ").strip()
                try:
                    new_port = int(new_port_str)
                    server.port = new_port
                    print("Port updated.")
                    save_config(bot.servers)
                except ValueError:
                    print("Invalid port number.")
            elif edit_choice == "3":
                current_mode = server.check_mode
                if current_mode == 'network':
                    new_mode = 'process'
                    process_name = input("Process name: ").strip()
                    if not process_name:
                        print("Process name cannot be empty.")
                        return
                    server.check_mode = new_mode
                    server.process_name = process_name
                    print("Switched to process checking.")
                    save_config(bot.servers)
                elif current_mode == 'process':
                    new_mode = 'network'
                    host = input("Host/IP: ").strip()
                    if not host:
                        print("Host cannot be empty.")
                        return
                    port_str = input("Port: ").strip()
                    try:
                        port = int(port_str)
                    except ValueError:
                        print("Invalid port number.")
                        return
                    server.check_mode = new_mode
                    server.host = host
                    server.port = port
                    print("Switched to network checking.")
                    save_config(bot.servers)
            elif edit_choice.lower() == 'b':
                pass
            else:
                print("Invalid choice.")
        else:
            print("Invalid server number.")
    except ValueError:
        print("Invalid input.")

def list_servers(bot):
    print("\n=== Server List ===")
    servers = bot.servers
    if not servers:
        print("No servers configured.")
        return
    for s in servers:
        status = "enabled" if s.enabled else "disabled"
        if s.check_mode == 'network':
            print(f"{s.name}: {s.host}:{s.port} - {status} [network]")
        elif s.check_mode == 'process':
            print(f"{s.name}: {s.process_name} - {status} [process]")
        else:
            print(f"{s.name}: - {status} [unknown mode]")
def show_status(bot):
    print("\n=== Bot Status ===")
    status_text = getattr(bot, 'last_status_text', None)
    if status_text:
        print(f"Current status: {status_text}")
    else:
        print("No activity set (no servers online)")
    print(f"Total servers: {len(bot.servers)}")
    enabled = sum(1 for s in bot.servers if s.enabled)
    print(f"Enabled servers: {enabled}")

def switch_check_mode_menu(bot):
    print(f"\n{Fore.YELLOW}=== Switch Check Mode ==={Style.RESET_ALL}")
    servers = bot.servers
    if not servers:
        print("No servers configured.")
        return
    for i, s in enumerate(servers, 1):
        mode = s.check_mode
        print(f"{i}. {s.name}: {mode}")
    choice = input(f"{Fore.GREEN}orangdbs>{Style.RESET_ALL} ").strip()
    if choice.lower() == 'b':
        return
    
    try:
        idx = int(choice) - 1
        if 0 <= idx < len(servers):
            server = servers[idx]
            if server.check_mode == 'network':
                process_name = input("Process name: ").strip()
                if not process_name:
                    print("Process name cannot be empty.")
                    return
                server.check_mode = 'process'
                server.process_name = process_name
                print(f"{server.name} now checks by process: {process_name}")
                save_config(bot.servers)
            elif server.check_mode == 'process':
                host = input("Host/IP: ").strip()
                if not host:
                    print("Host cannot be empty.")
                    return
                port_str = input("Port: ").strip()
                try:
                    port = int(port_str)
                except ValueError:
                    print("Invalid port number.")
                    return
                server.check_mode = 'network'
                server.host = host
                server.port = port
                print(f"{server.name} now checks by network: {host}:{port}")
                save_config(bot.servers)
        else:
            print("Invalid server number.")
    except ValueError:
        print("Invalid input.")

def main():
    parser = argparse.ArgumentParser(description="OrangDBS - Game Server Detection Bot")
    parser.add_argument('--no-cli', action='store_true', help='Run without CLI interface')
    parser.add_argument('--status', action='store_true', help='Show current status and exit')
    parser.add_argument('-textmode', '--textmode', action='store_true', help='Run in text mode (display status updates)')
    args = parser.parse_args()
    config_file = 'config.json'
    if os.path.exists(config_file):
        with open(config_file, 'r') as f:
            servers_data = json.load(f)
        servers = []
        for data in servers_data:
            server = ServerChecker(
                name=data['name'],
                host=data.get('host', 'localhost'),
                port=data.get('port', 25565),
                enabled=data.get('enabled', True),
                check_mode=data.get('check_mode', 'network'),
                process_name=data.get('process_name')
            )
            if server.process_name is None:
                if data.get('game_type') == 'minecraft':
                    server.process_name = 'java'
                elif data.get('game_type') == 'cs2':
                    server.process_name = 'cs2'
                elif data.get('game_type') == 'scpsl':
                    server.process_name = 'LocalAdmin'
                elif data.get('game_type') == 'terraria':
                    server.process_name = 'TerrariaServer.bin.x86_64'
                elif data.get('game_type') == 'css':
                    server.process_name = 'srcds_run'
            servers.append(server)
    else:
        servers = []
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        print("Please set the DISCORD_TOKEN environment variable")
        sys.exit(1)

    bot = OrangDBS(servers, textmode=args.textmode, no_cli=args.no_cli)
    if args.status:
        print(BANNER)
        print("Bot is not running.")
        print(f"Total servers configured: {len(servers)}")
        enabled = sum(1 for s in servers if s.enabled)
        print(f"Enabled servers: {enabled}")
        print("\nServer List:")
        for s in servers:
            status = "enabled" if s.enabled else "disabled"
            if s.check_mode == 'network':
                print(f"  {s.name}: {s.host}:{s.port} - {status} [network]")
            elif s.check_mode == 'process':
                print(f"  {s.name}: {s.process_name} - {status} [process]")
            else:
                print(f"  {s.name}: - {status} [unknown mode]")
        return

    bot.run(token)

if __name__ == "__main__":
    main()
