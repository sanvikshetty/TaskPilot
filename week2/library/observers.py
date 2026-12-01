class AvailabilityObserver:
    def update(self, event, book):
        raise NotImplementedError


class ConsoleNotifier(AvailabilityObserver):
    def update(self, event, book):
        print(f"[Library update] {book['title']} is now {event}.")


class NotificationCenter:
    def __init__(self):
        self._observers = []

    def subscribe(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def unsubscribe(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, event, book):
        for observer in list(self._observers):
            observer.update(event, book)
