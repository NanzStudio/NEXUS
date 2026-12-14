#!/usr/bin/env bash
set -e

CYAN='\033[1;36m'
WHITE='\033[97m'
GRAY='\033[37m'
RESET='\033[0m'

clear
echo -e "${CYAN}┌──────────────────────────────────────────────┐${RESET}"
echo -e "${CYAN}│${WHITE}      NEXUS v1.0 - Installer Lintas OS        ${CYAN}│${RESET}"
echo -e "${CYAN}│${GRAY}             Github : NanzStudio              ${CYAN}│${RESET}"
echo -e "${CYAN}└──────────────────────────────────────────────┘${RESET}\n"

OS_TYPE="$(uname -s)"
IS_TERMUX=0
if [[ -n "$PREFIX" && "$PREFIX" == *"com.termux"* ]]; then
    IS_TERMUX=1
fi

echo -e "${CYAN}[1/3] Mendeteksi sistem operasi...${RESET}"
if [[ $IS_TERMUX -eq 1 ]]; then
    echo -e "${WHITE} -> Lingkungan terdeteksi: Termux (Android)${RESET}"
    pkg update -y && pkg upgrade -y
    pkg install -y python ffmpeg termux-api git curl
elif [[ "$OS_TYPE" == "Linux" ]]; then
    echo -e "${WHITE} -> Lingkungan terdeteksi: Linux${RESET}"
    if command -v apt-get >/dev/null 2>&1; then
        sudo apt-get update -y && sudo apt-get install -y python3 python3-pip ffmpeg git curl libnotify-bin xclip
    elif command -v pacman >/dev/null 2>&1; then
        sudo pacman -Sy --noconfirm python python-pip ffmpeg git curl libnotify xclip
    fi
elif [[ "$OS_TYPE" == "Darwin" ]]; then
    echo -e "${WHITE} -> Lingkungan terdeteksi: macOS${RESET}"
    if command -v brew >/dev/null 2>&1; then
        brew install python ffmpeg git
    fi
fi

echo -e "\n${CYAN}[2/3] Memasang dependensi Python dari requirements.txt...${RESET}"
PYTHON_BIN=$(command -v python3 || command -v python)
$PYTHON_BIN -m pip install --upgrade pip >/dev/null 2>&1 || true
$PYTHON_BIN -m pip install -r requirements.txt

echo -e "\n${CYAN}[3/3] Mengatur perintah global 'nexus'...${RESET}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ $IS_TERMUX -eq 1 ]]; then
    cat << WRAPPER > "$PREFIX/bin/nexus"
#!/usr/bin/env bash
$PYTHON_BIN "$SCRIPT_DIR/nexus.py" "\$@"
WRAPPER
    chmod +x "$PREFIX/bin/nexus"
else
    RC_FILE="$HOME/.bashrc"
    [[ "$SHELL" == *"zsh"* ]] && RC_FILE="$HOME/.zshrc"
    sed -i '/alias nexus=/d' "$RC_FILE" 2>/dev/null || true
    echo "alias nexus=\"$PYTHON_BIN $SCRIPT_DIR/nexus.py\"" >> "$RC_FILE"
fi

echo -e "\n${CYAN}[+] Instalasi selesai.${RESET}"
echo -e "${WHITE}Ketik perintah berikut untuk memulai:${RESET}"
echo -e "${CYAN}    nexus${RESET}\n"
