#!/bin/bash
set -e

echo "================================================"
echo "Starting Windows Desktop Environment..."
echo "================================================"

# Wait for X server
echo "Waiting for X server..."
timeout=30
while [ $timeout -gt 0 ]; do
    if xdpyinfo -display :99 >/dev/null 2>&1; then
        echo "X server is ready!"
        break
    fi
    sleep 1
    ((timeout--))
done

if [ $timeout -eq 0 ]; then
    echo "ERROR: X server failed to start"
    exit 1
fi

# Configure Git
echo "Configuring Git..."
git config --global user.email "${GIT_EMAIL:-user@railway.app}"
git config --global user.name "${GIT_NAME:-Railway User}"
git config --global credential.helper store

# Clone GitHub repository if specified
if [ ! -z "$GITHUB_REPO" ] && [ ! -z "$GITHUB_TOKEN" ]; then
    WORKSPACE_DIR="/root/workspace"
    if [ ! -d "$WORKSPACE_DIR/.git" ]; then
        echo "Cloning GitHub repository: $GITHUB_REPO"
        mkdir -p "$WORKSPACE_DIR"
        git clone "https://${GITHUB_TOKEN}@github.com/${GITHUB_REPO}.git" "$WORKSPACE_DIR" || {
            echo "Warning: Could not clone repository"
        }
    fi
fi

# Try to restore from GitHub backup
if [ ! -z "$GITHUB_TOKEN" ] && [ ! -z "$GITHUB_REPO" ]; then
    echo "Checking for GitHub backup..."
    /app/scripts/restore-from-github.sh 2>/dev/null || {
        echo "No GitHub backup found or restore failed. Continuing..."
    }
fi

# Check if apps are already installed
if [ ! -d "$WINEPREFIX/drive_c/Program Files/Google" ] || [ ! -d "$WINEPREFIX/drive_c/Program Files/Kiro" ]; then
    echo "First run detected. Installing applications..."
    /app/scripts/install-apps.sh
else
    echo "Applications already installed. Skipping installation..."
fi

# Restore backup if exists
if [ -f "/data/backup/wine-backup.tar.gz" ]; then
    echo "Backup found. Restoring..."
    /app/scripts/restore.sh
fi

echo "================================================"
echo "Desktop Environment Ready!"
echo "================================================"
echo "Access via browser at: http://localhost:6080/vnc.html"
echo "VNC Password: $VNC_PASSWORD"
echo "================================================"

# Start File Manager
echo "Starting File Manager..."
DISPLAY=:99 pcmanfm /root/workspace &

sleep 2

# Auto-start Chrome
echo "Starting Chrome..."
DISPLAY=:99 wine "C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe" &

# Wait a bit
sleep 5

# Auto-start Kiro if available
if [ -f "$WINEPREFIX/drive_c/Program Files/Kiro/Kiro.exe" ]; then
    echo "Starting Kiro..."
    DISPLAY=:99 wine "C:\\Program Files\\Kiro\\Kiro.exe" &
else
    echo "Kiro not found at expected location. Searching..."
    find "$WINEPREFIX/drive_c/" -name "Kiro.exe" -o -name "kiro.exe" 2>/dev/null | while read -r kiro_path; do
        echo "Found Kiro at: $kiro_path"
        DISPLAY=:99 wine "$kiro_path" &
        break
    done
fi

# Create desktop shortcuts
mkdir -p /root/Desktop

# File Manager shortcut
cat > /root/Desktop/file-manager.desktop <<EOF
[Desktop Entry]
Type=Application
Name=File Manager
Exec=pcmanfm /root/workspace
Icon=folder
Terminal=false
EOF

# Backup Panel shortcut
cat > /root/Desktop/backup-panel.desktop <<EOF
[Desktop Entry]
Type=Application
Name=Backup Panel
Exec=firefox http://localhost:8080
Icon=system-backup
Terminal=false
EOF

chmod +x /root/Desktop/*.desktop

# Keep script running
echo "Startup complete. Keeping container alive..."
tail -f /dev/null
