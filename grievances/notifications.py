"""
Handles sending notifications (e.g. SMS/status updates) without
blocking the main request. We simulate this using Python's threading
module — the notification runs in the background while Django
immediately returns a response to the user.
"""

import threading


def _send_notification(message):
    # In a real system, this is where you'd call an SMS/email API.
    # For now, we just print it, simulating a background task.
    print(f"[NOTIFICATION] {message}")


def notify(message):
    """
    Fires a notification on a separate thread so the main request
    doesn't wait for it to finish (non-blocking).
    """
    thread = threading.Thread(target=_send_notification, args=(message,))
    thread.start()