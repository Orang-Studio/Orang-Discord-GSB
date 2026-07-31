# Discord-GSB

Discord Game Servers Bot that detects games and sets status to bot of what game you play!

> [!NOTE]
> This program will be rewritten. Do not use it now!


## OS Support

| OS | Support |
|------|-------------|
| Linux | Hell yea, only this now |
| Windows | Port it |


## Usage

### With Interactive CLI (default)
```bash
python orangdbs.py
```
This starts the bot with an interactive menu-based CLI for configuration.

### Text Mode (status updates in terminal)
```bash
python orangdbs.py -textmode
```
Runs the bot and displays real-time status updates in the terminal.

### Without CLI (background mode)
```bash
python orangdbs.py --no-cli
```
This starts the bot configured as-is without the CLI interface.

## Features

* **Simple CLI** – Works in terminal and has custom manage panel.
* **Headless Mode** - The Status and Loop of the app --no-cli mode.
* **Fully Configurable** – You can add disable/enable and select mode of checking!
* **Secure** - Stores token securely and doesn't open port.
---

## Interactive CLI Menu

The CLI provides a numbered menu system:

1. **Enable/Disable servers** - Toggle monitoring for individual servers
2. **Add server** - Add a new server with guided prompts
3. **Remove server** - Remove an existing server
4. **Edit server** - Modify server properties (host, port, game type)
5. **List servers** - Display all configured servers
6. **Show status** - Display current bot activity and statistics
7. **Save configuration** - Save changes to config.json
8. **Quit** - Exit the program (auto-saves configuration)

---

## Supported Games

- Minecraft
- Counter-Strike 2 (CS2)
- SCP: Secret Laboratory (LocalAdmin)
- Terraria
- Counter-Strike: Source
- Add yours!

## Status Format

When a server is online, the bot will set its status to:
"The {Server Name}, {Server Name} is online and operational!"

## Configuration

Servers are stored in `config.json`. You can edit this file directly or use the CLI commands to modify the configuration. Changes are saved when you use the `save` command or quit the bot.

---

## License

This project is released under the GPLv3 License. See [LICENSE](LICENSE) for details.

---

Made with 🧡  by *adasjusk*