from abc import ABC, abstractmethod
from restaurant.models import Order, OrderStatus


class KitchenCommand(ABC):
    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def undo(self):
        pass


class PrepareOrderCommand(KitchenCommand):
    def __init__(self, order: Order):
        self.order = order
        self.previous_status = order.status

    def execute(self):
        if self.order.status == OrderStatus.CANCELLED:
            raise ValueError("Cancelled order cannot be prepared.")

        if self.order.status == OrderStatus.PAID:
            raise ValueError("Paid order cannot be prepared again.")

        self.order.status = OrderStatus.PREPARING
        self.order.save()
        return self.order

    def undo(self):
        self.order.status = self.previous_status
        self.order.save()
        return self.order


class CancelOrderCommand(KitchenCommand):
    def __init__(self, order: Order):
        self.order = order
        self.previous_status = order.status

    def execute(self):
        if self.order.status == OrderStatus.PAID:
            raise ValueError("Paid order cannot be cancelled.")

        self.order.status = OrderStatus.CANCELLED
        self.order.save()
        return self.order

    def undo(self):
        self.order.status = self.previous_status
        self.order.save()
        return self.order


class KitchenQueue:
    def __init__(self):
        self.history = []

    def execute_command(self, command: KitchenCommand):
        result = command.execute()
        self.history.append(command)
        return result

    def undo_last_action(self):
        if not self.history:
            raise ValueError("No kitchen command to undo.")

        command = self.history.pop()
        return command.undo()


kitchen_queue = KitchenQueue()