#!/bin/sh
# Instala o tiktok-agent-skill-br no Mac ou no Linux: pytest e o comando "tt".
set -e
cd "$(dirname "$0")"
echo "Instalando o tiktok-agent-skill-br..."
if ! command -v python3 >/dev/null 2>&1; then
  echo "Python 3 não encontrado. Instale em https://www.python.org/downloads/ e rode de novo."
  exit 1
fi
if python3 -m pytest --version >/dev/null 2>&1; then
  echo "pytest já instalado."
else
  python3 -m pip install --user --upgrade pytest 2>/dev/null \
    || python3 -m pip install --user --upgrade --break-system-packages pytest
fi
chmod +x tt tt.py verificar.py
mkdir -p "$HOME/.local/bin"
ln -sf "$(pwd)/tt" "$HOME/.local/bin/tt"
case ":$PATH:" in
  *":$HOME/.local/bin:"*) echo "Comando tt instalado." ;;
  *) echo "Comando tt instalado em ~/.local/bin. Para usar de qualquer pasta, ponha no ~/.zshrc ou ~/.bashrc:"
     echo '  export PATH="$HOME/.local/bin:$PATH"' ;;
esac
python3 verificar.py || true
