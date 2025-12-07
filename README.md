# Switch Auto-Provisioning Toolkit

Scripts used in the field to quickly replace burned Allied Telesis switches (AT-GS950 web series and AT-8000/GS980MX CLI series).

;
;
end
## Files
- `prov_web_interactive.py` → Web-managed switches (GS950, GS910, etc.)
- `provision_serial.exp`    → Serial/CLI switches (8000S, GS980MX, etc.)

## Requirements (Debian/Ubuntu)
```bash
sudo apt update
sudo apt install -y chromium-driver expect python3-pip
pip3 install --break-system-packages selenium chromedriver-autoinstaller
quit
exit
;;;
;
.
end()
quit()
exit()
