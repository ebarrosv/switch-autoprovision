#!/usr/bin/env python3

#!/usr/bin/env python3

import sys
import socket
import time
from selenium import webdriver
import chromedriver_autoinstaller
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException

# Auto-install correct chromedriver version (no more version errors)
chromedriver_autoinstaller.install()

# ====================== INTERACTIVE INPUT ======================
print("=== Allied Telesis Web Switch Provisioning Tool ===\n")
NEW_IP      = input("Enter the new management IP      : ").strip() or "169.254.2.4"
SUBNET_MASK = input("Enter the subnet mask            : ").strip() or "255.255.0.0"
GATEWAY     = input("Enter the default gateway (blank if none): ").strip()

if not NEW_IP:
    print("IP cannot be empty!")
    sys.exit(1)

print(f"\nTarget configuration:")
print(f"   IP      : {NEW_IP}")
print(f"   Mask    : {SUBNET_MASK}")
print(f"   Gateway : {GATEWAY or 'none'}")
print("-" * 50)

# ====================== FIXED VALUES ======================
OLD_IP    = "192.168.1.1"
USERNAME  = "manager"
PASSWORD  = "friend"
TIMEOUT   = 120   # seconds to wait for the new IP to appear

# ====================== HELPERS ======================
def wait_for_tcp(host, port=80, timeout=120):
    print(f"Waiting for {host}:{port} to come online (max {timeout}s)...", end="")
    deadline = time.time() + timeout
    while time.time() < deadline:
        s = socket.socket()
        s.settimeout(1)
        try:
            s.connect((host, port))
            s.close()
            print(" OK")
            return True
        except:
            print(".", end="", flush=True)
            time.sleep(3)
    print(" TIMEOUT")
    return False

def wait_for_unreachable(host, port=80, timeout=30):
    print(f"Waiting for old IP {host} to disappear...", end="")
    deadline = time.time() + timeout
    while time.time() < deadline:
        s = socket.socket()
        s.settimeout(1)
        try:
            s.connect((host, port))
            s.close()
            time.sleep(2)
            print(".", end="", flush=True)
        except:
            print(" gone")
            return True
    print(" still reachable")
    return False

def create_driver():
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    return webdriver.Chrome(options=options)

def login(driver, url):
    driver.get(url)
    try:
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.NAME, "username")))
        driver.find_element(By.NAME, "username").clear()
        driver.find_element(By.NAME, "username").send_keys(USERNAME)
        driver.find_element(By.NAME, "password").clear()
        driver.find_element(By.NAME, "password").send_keys(PASSWORD)
        driver.find_element(By.XPATH, "//input[@type='submit' or contains(@value,'Login')]").click()
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.ID, "menu")))
        print("Login OK")
    except TimeoutException:
        print("Login failed – check credentials or web UI")
        sys.exit(1)

def apply_ip_config(driver):
    driver.find_element(By.LINK_TEXT, "System").click()
    driver.find_element(By.LINK_TEXT, "IP Setup").click()

    driver.find_element(By.ID, "ipaddrm1").click()  # Static IP radio button
    driver.find_element(By.NAME, "ipaddr").clear()
    driver.find_element(By.NAME, "ipaddr").send_keys(NEW_IP)
    driver.find_element(By.NAME, "subnet").clear()
    driver.find_element(By.NAME, "subnet").send_keys(SUBNET_MASK)
    if GATEWAY:
        driver.find_element(By.NAME, "gateway").clear()
        driver.find_element(By.NAME, "gateway").send_keys(GATEWAY)
    driver.find_element(By.NAME, "apply").click()
    print("New IP configuration applied")

def set_all_ports_vlan1(driver):
    driver.find_element(By.LINK_TEXT, "Bridge").click()
    driver.find_element(By.PARTIAL_LINK_TEXT, "VLAN").click()
    driver.find_element(By.LINK_TEXT, "Port Settings").click()

    driver.find_element(By.ID, "selectall").click()
    driver.find_element(By.NAME, "pvid").clear()
    driver.find_element(By.NAME, "pvid").send_keys("1")
    driver.find_element(By.XPATH, "//select[@name='mode']/option[text()='Access']").click()
    driver.find_element(By.NAME, "apply").click()
    print("All ports set to Access VLAN 1")

def save_config(driver):
    driver.find_element(By.LINK_TEXT, "Tools").click()
    driver.find_element(By.LINK_TEXT, "Save Settings").click()
    driver.find_element(By.NAME, "save").click()
    print("Configuration saved to flash")

def verify_config(driver):
    driver.get(f"http://{NEW_IP}")
    login(driver, f"http://{NEW_IP}")

    driver.find_element(By.LINK_TEXT, "System").click()
    driver.find_element(By.LINK_TEXT, "IP Setup").click()

    current_ip   = driver.find_element(By.NAME, "ipaddr").get_attribute("value").strip()
    current_mask = driver.find_element(By.NAME, "subnet").get_attribute("value").strip()

    if current_ip != NEW_IP:
        print(f"VERIFICATION FAILED – IP is {current_ip}, expected {NEW_IP}")
        sys.exit(1)
    if current_mask != SUBNET_MASK:
        print(f"VERIFICATION FAILED – mask is {current_mask}, expected {SUBNET_MASK}")
        sys.exit(1)

    print(f"VERIFICATION SUCCESSFUL – switch is correctly configured on {NEW_IP}/{SUBNET_MASK}")

# ====================== MAIN ======================
print("Connecting to default IP 192.168.1.1 ...")
driver = create_driver()
try:
    login(driver, f"http://{OLD_IP}")
    apply_ip_config(driver)
    set_all_ports_vlan1(driver)
    save_config(driver)
finally:
    driver.quit()

# Wait for the switch to change IP
wait_for_unreachable(OLD_IP)
if not wait_for_tcp(NEW_IP, timeout=TIMEOUT):
    print(f"Switch never appeared on {NEW_IP} – check cable/power")
    sys.exit(1)

time.sleep(5)  # give the web server a moment

# Final verification
print("Verifying configuration on the new IP...")
driver = create_driver()
try:
    verify_config(driver)
    print("\nSwitch fully provisioned and verified!")
except Exception as e:
    print(f"Verification failed: {e}")
finally:
    driver.quit()
