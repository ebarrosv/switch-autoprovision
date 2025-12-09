# Switch Auto-Provisioning Toolkit

Scripts used in the field to quickly provision and replace failed Allied Telesis switches (AT-GS950 web series and AT-8000/GS980MX CLI series) via web interface.

## Files
- `prov_web_interactive.py` → Web-managed switches (GS950, GS910, etc.)

## Requirements (Debian/Ubuntu)
```bash
sudo apt update
sudo apt install -y chromium-driver expect python3-pip
pip3 install --break-system-packages selenium chromedriver-autoinstaller

Usually the startup IP is the type 192.168.1.1 so we target those cases.
Proceed to connect to provisioning lab PC
Execute by activating source .venv/bin/activate && python prov_web_interactive.py
