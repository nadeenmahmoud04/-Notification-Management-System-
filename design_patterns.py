"""
SWA Final Project - Design Patterns Implementation
Three design patterns: Singleton, Observer, Factory
Program: Notification Management System
"""

# ============================================================
# PATTERN 1: SINGLETON
# Ensures only one instance of NotificationConfig exists
# ============================================================

class NotificationConfig:
    """
    Singleton - Global configuration for the notification system.
    Guarantees a single shared config instance across the entire app.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.app_name = "NotifyApp"
            cls._instance.max_retries = 3
            cls._instance.debug_mode = False
        return cls._instance

    def update(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)

    def __repr__(self):
        return (f"NotificationConfig(app='{self.app_name}', "
                f"max_retries={self.max_retries}, debug={self.debug_mode})")


# ============================================================
# PATTERN 2: OBSERVER
# Notifies subscribed listeners whenever an event fires
# ============================================================

class EventManager:
    """
    Observer - Manages event subscriptions and broadcasts.
    Publishers fire events; subscribers react without tight coupling.
    """
    def __init__(self):
        self._listeners: dict[str, list] = {}

    def subscribe(self, event_type: str, listener):
        self._listeners.setdefault(event_type, []).append(listener)

    def unsubscribe(self, event_type: str, listener):
        if event_type in self._listeners:
            self._listeners[event_type].remove(listener)

    def notify(self, event_type: str, data: dict):
        for listener in self._listeners.get(event_type, []):
            listener.update(event_type, data)


class Observer:
    """Base observer interface."""
    def update(self, event_type: str, data: dict):
        raise NotImplementedError


class EmailObserver(Observer):
    def update(self, event_type: str, data: dict):
        print(f"  [EmailObserver] Sending email for '{event_type}': {data['message']}")


class SMSObserver(Observer):
    def update(self, event_type: str, data: dict):
        print(f"  [SMSObserver]   Sending SMS  for '{event_type}': {data['message']}")


class LogObserver(Observer):
    def __init__(self):
        self.logs = []

    def update(self, event_type: str, data: dict):
        entry = f"LOG [{event_type}] → {data['message']}"
        self.logs.append(entry)
        print(f"  [LogObserver]   {entry}")


# ============================================================
# PATTERN 3: FACTORY METHOD
# Creates Notification objects without exposing creation logic
# ============================================================

class Notification:
    """Base notification product."""
    def __init__(self, recipient: str, message: str):
        self.recipient = recipient
        self.message = message

    def send(self):
        raise NotImplementedError

    def __repr__(self):
        return f"{self.__class__.__name__}(to='{self.recipient}')"


class EmailNotification(Notification):
    def send(self):
        return f"Email → {self.recipient}: {self.message}"


class SMSNotification(Notification):
    def send(self):
        return f"SMS   → {self.recipient}: {self.message}"


class PushNotification(Notification):
    def send(self):
        return f"Push  → {self.recipient}: {self.message}"


class NotificationFactory:
    """
    Factory - Creates the correct Notification subclass based on channel.
    Decouples object creation from usage; adding new channels requires
    no changes to client code.
    """
    _registry = {
        "email": EmailNotification,
        "sms":   SMSNotification,
        "push":  PushNotification,
    }

    @classmethod
    def create(cls, channel: str, recipient: str, message: str) -> Notification:
        channel = channel.lower()
        if channel not in cls._registry:
            raise ValueError(f"Unknown channel '{channel}'. "
                             f"Available: {list(cls._registry)}")
        return cls._registry[channel](recipient, message)

    @classmethod
    def register_channel(cls, name: str, klass):
        """Open/Closed: extend without modifying existing code."""
        cls._registry[name] = klass


# ============================================================
# DEMO
# ============================================================

def run_demo():
    print("=" * 60)
    print("  Notification Management System — Design Patterns Demo")
    print("=" * 60)

    # --- Singleton ---
    print("\n[1] SINGLETON — NotificationConfig")
    cfg1 = NotificationConfig()
    cfg2 = NotificationConfig()
    cfg1.update(debug_mode=True, app_name="NotifyPro")
    print(f"  cfg1 is cfg2: {cfg1 is cfg2}")   # True
    print(f"  {cfg2}")                          # reflects cfg1 changes

    # --- Factory ---
    print("\n[2] FACTORY — Creating notifications")
    notifications = [
        NotificationFactory.create("email", "alice@example.com", "Your order shipped!"),
        NotificationFactory.create("sms",   "+1-555-0100",        "OTP: 482910"),
        NotificationFactory.create("push",  "device-xyz",         "New message from Bob"),
    ]
    for n in notifications:
        print(f"  {n.send()}")

    # --- Observer ---
    print("\n[3] OBSERVER — Event broadcasting")
    manager = EventManager()
    email_obs = EmailObserver()
    sms_obs   = SMSObserver()
    log_obs   = LogObserver()

    manager.subscribe("order.placed",   email_obs)
    manager.subscribe("order.placed",   log_obs)
    manager.subscribe("password.reset", sms_obs)
    manager.subscribe("password.reset", email_obs)
    manager.subscribe("password.reset", log_obs)

    manager.notify("order.placed",   {"message": "Order #1042 confirmed"})
    manager.notify("password.reset", {"message": "Reset link: https://..."})

    print(f"\n  Log history ({len(log_obs.logs)} entries):")
    for entry in log_obs.logs:
        print(f"    • {entry}")

    print("\n" + "=" * 60)
    print("  All three patterns executed successfully.")
    print("=" * 60)


if __name__ == "__main__":
    run_demo()
