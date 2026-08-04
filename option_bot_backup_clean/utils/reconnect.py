# option_bot/utils/reconnect.py
# AUTO RECONNECT SYSTEM
# Jai Jagannath 🙏

import time


class ReconnectManager:

    def __init__(self, log_func, max_retry=5):
        self.log = log_func
        self.max_retry = max_retry
        self.retry_count = 0
        self.last_success = time.time()

    def success(self):
        self.retry_count = 0
        self.last_success = time.time()

    def fail(self, reason=""):
        self.retry_count += 1
        self.log("RECONNECT", f"⚠️ Fail {self.retry_count}/{self.max_retry} | {reason}")

        if self.retry_count >= self.max_retry:
            self.log("RECONNECT", "🚨 MAX RETRY HIT → WAITING 30s")
            time.sleep(30)
            self.retry_count = 0

    def is_alive(self, timeout=5):
        return (time.time() - self.last_success) < timeout

    def wait_and_retry(self):
        time.sleep(2)
