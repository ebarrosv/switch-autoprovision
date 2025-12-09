# Switch Auto-Provisioning Toolkit

Scripts used in the field to quickly provision and replace failed Allied Telesis switches (AT-GS950 web series and AT-8000/GS980MX CLI series) via web interface.

## Files
- `prov_web_interactive.py` → Web-managed switches (GS950, GS910, etc.)
- 
```bash
# System packages (Debian/Ubuntu)
sudo apt update && sudo apt install -y chromium-chromedriver python3-venv


# Project setup
git clone https://github.com/ebarrosv/switch-autoprovision.git
cd switch-autoprovision
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Run (default target: 192.168.1.1 – direct console cable or isolated VLAN)
python prov_web_interactive.py
