#!/bin/bash
echo "Setting up OrangDBS Discord Bot..."
if ! command -v python3 &> /dev/null; then
    echo "Python 3 is not installed. Please install Python 3 first."
    exit 1
fi
echo "Creating virtual environment..."
python3 -m venv .venv
echo "Activating virtual environment..."
source .venv/bin/activate
echo "Upgrading pip..."
pip install --upgrade pip
echo "Installing requirements..."
pip install -r requirements.txt
if [ ! -f .env ]; then
    echo "Setting up Discord token..."
    echo "Please enter your Discord bot token:"
    read -s token
    echo "DISCORD_TOKEN=$token" > .env
    echo ".env file created with your token."
else
    echo ".env file already exists."
fi
if [ ! -f config.json ]; then
    echo "Creating default config.json..."
    cat > config.json << 'EOF'
[
    {
        "name": "Minecraft",
        "host": "localhost",
        "port": 25565,
        "game_type": "minecraft",
        "enabled": true,
        "check_mode": "network",
        "process_name": "java"
    },
    {
        "name": "CS2",
        "host": "localhost",
        "port": 27015,
        "game_type": "cs2",
        "enabled": true,
        "check_mode": "network",
        "process_name": "cs2"
    },
    {
        "name": "SCP:SL LocalAdmin",
        "host": "localhost",
        "port": 7777,
        "game_type": "scpsl",
        "enabled": true,
        "check_mode": "network",
        "process_name": "LocalAdmin"
    },
    {
        "name": "Terraria",
        "host": "localhost",
        "port": 7777,
        "game_type": "terraria",
        "enabled": true,
        "check_mode": "network",
        "process_name": "TerrariaServer.bin.x86_64"
    },
    {
        "name": "CS Source",
        "host": "localhost",
        "port": 27015,
        "game_type": "css",
        "enabled": true,
        "check_mode": "network",
        "process_name": "srcds_run"
    }
]
EOF
    echo "Default config.json created."
else
    echo "config.json already exists."
fi
echo "Setup complete!"
echo "Use ./run.sh"
cat > run.sh << 'EOF'
#!/bin/bash
source .venv/bin/activate
python orangdbs.py "$@"
EOF
chmod +x run.sh