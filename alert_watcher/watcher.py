import os
import json
import time
import requests
import datetime
from collections import deque
from dotenv import load_dotenv

load_dotenv()

# --- Configuration ---
LOG_FILE = '/var/log/nginx/access.log'
SLACK_WEBHOOK = os.getenv('SLACK_WEBHOOK_URL')
ERROR_THRESHOLD = float(os.getenv('ERROR_RATE_THRESHOLD', 2))
WINDOW_SIZE = int(os.getenv('WINDOW_SIZE', 200))
ALERT_COOLDOWN = int(os.getenv('ALERT_COOLDOWN_SEC', 300))
MAINTENANCE_MODE = os.getenv('MAINTENANCE_MODE', 'false') == 'true'

# --- State ---
last_pool = None
last_alert_time = 0
recent_statuses = deque(maxlen=WINDOW_SIZE)

# --- Utility Functions ---
def current_time():
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def slack_post(message: str):
    """Send message to Slack."""
    if not SLACK_WEBHOOK or MAINTENANCE_MODE:
        return
    try:
        requests.post(SLACK_WEBHOOK, json={"text": message})
    except Exception as e:
        print(f"Slack post failed: {e}")

# --- Alerts ---
def alert_failover(previous_pool: str, current_pool: str):
    """Send formatted failover alert."""
    msg = (
        f":rotating_light: *Alert: Failover*\n"
        f":arrows_counterclockwise: *Failover Detected*\n"
        f"• *Previous Pool:* {previous_pool}\n"
        f"• *Current Pool:* {current_pool}\n"
        f"• *Time:* {current_time()}\n"
        f"• *Action:* Verify {previous_pool} pool health and investigate cause\n"
        f"_DevOps Stage 3 Alert Watcher | Today at {datetime.datetime.now().strftime('%H:%M')}_"
    )
    slack_post(msg)

def alert_error_rate(rate: float):
    """Send formatted high error-rate alert."""
    msg = (
        f":rotating_light: *Alert: Elevated Error Rate*\n"
        f":warning: *Error Threshold Exceeded*\n"
        f"• *Error Rate:* {rate:.2f}%\n"
        f"• *Threshold:* {ERROR_THRESHOLD}%\n"
        f"• *Window Size:* Last {WINDOW_SIZE} requests\n"
        f"• *Time:* {current_time()}\n"
        f"• *Action:* Investigate upstream service health and retry logic\n"
        f"_DevOps Stage 3 Alert Watcher | Today at {datetime.datetime.now().strftime('%H:%M')}_"
    )
    slack_post(msg)

# --- Detection ---
def check_failover(pool: str):
    """Detect failover events and alert."""
    global last_pool, last_alert_time
    now = time.time()

    if last_pool and last_pool != pool and (now - last_alert_time) > ALERT_COOLDOWN:
        alert_failover(last_pool, pool)
        last_alert_time = now

    last_pool = pool

def check_error_rate():
    """Detect high 5xx error rate and alert."""
    global last_alert_time
    if not recent_statuses:
        return

    errors = sum(1 for s in recent_statuses if s >= 500)
    rate = (errors / len(recent_statuses)) * 100
    now = time.time()

    if rate > ERROR_THRESHOLD and (now - last_alert_time) > ALERT_COOLDOWN:
        alert_error_rate(rate)
        last_alert_time = now

# --- Log Tailing ---
def tail_log():
    """Continuously read Nginx access logs."""
    with open(LOG_FILE, 'r') as f:
        f.seek(0, 2)  # Move to end
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.1)
                continue
            try:
                entry = json.loads(line)
                pool = entry.get('pool')
                status = entry.get('status', 0)
                recent_statuses.append(status)
                check_failover(pool)
                check_error_rate()
            except json.JSONDecodeError:
                continue

# --- Main ---
if __name__ == "__main__":
    print("Alert watcher started — monitoring Nginx logs...")
    tail_log()
