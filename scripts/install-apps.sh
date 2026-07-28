#!/bin/bash
set -e

echo "================================================"
echo "Installing Windows Applications via Wine..."
echo "================================================"

# Initialize Wine prefix
echo "Initializing Wine prefix..."
wineboot -u
sleep 5

# Install basic Windows components
echo "Installing basic Windows components..."
winetricks -q corefonts vcrun2019 dotnet48

# Download and Install Chrome
echo "Downloading Google Chrome..."
CHROME_URL="https://dl.google.com/chrome/install/latest/chrome_installer.exe"
wget -O /tmp/chrome_installer.exe "$CHROME_URL"

echo "Installing Chrome..."
wine /tmp/chrome_installer.exe /silent /install
sleep 10

# Download and Install Kiro
echo "Downloading Kiro from kiro.dev..."
KIRO_URL="https://downloads.kiro.dev/latest/windows/x64"

# Try to download Kiro installer
wget -O /tmp/KiroSetup.exe "$KIRO_URL" || {
    echo "Warning: Could not download Kiro from direct URL"
    echo "Attempting alternative download..."
    # Fallback URL if the first one fails
    wget -O /tmp/KiroSetup.exe "https://kiro.dev/downloads/windows" || {
        echo "ERROR: Could not download Kiro installer"
        echo "Please manually download from https://kiro.dev/downloads/"
        exit 1
    }
}

echo "Installing Kiro..."
# Try silent installation
wine /tmp/KiroSetup.exe /S /silent /verysilent /norestart || {
    echo "Silent install failed, trying regular install..."
    wine /tmp/KiroSetup.exe
}

sleep 10

# Clean up
echo "Cleaning up installers..."
rm -f /tmp/chrome_installer.exe /tmp/KiroSetup.exe

echo "================================================"
echo "Installation Complete!"
echo "================================================"

# List installed programs
echo "Installed programs:"
ls -la "$WINEPREFIX/drive_c/Program Files/" || true
ls -la "$WINEPREFIX/drive_c/Program Files (x86)/" || true

# Create desktop shortcuts
echo "Creating shortcuts..."
mkdir -p /root/Desktop

# Chrome shortcut
cat > /root/Desktop/chrome.desktop <<EOF
[Desktop Entry]
Type=Application
Name=Google Chrome
Exec=wine "C:\\\\Program Files\\\\Google\\\\Chrome\\\\Application\\\\chrome.exe"
Icon=chrome
Terminal=false
EOF

# Kiro shortcut
cat > /root/Desktop/kiro.desktop <<EOF
[Desktop Entry]
Type=Application
Name=Kiro IDE
Exec=wine "C:\\\\Program Files\\\\Kiro\\\\Kiro.exe"
Icon=kiro
Terminal=false
EOF

chmod +x /root/Desktop/*.desktop

echo "Shortcuts created on desktop"
