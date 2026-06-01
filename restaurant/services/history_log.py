from collections import Counter
from restaurant.models import OrderHistoryRecord


class OrderHistoryLog:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(OrderHistoryLog, cls).__new__(cls)
        return cls._instance

    def add_record(self, order, total):
        items_summary = ", ".join([
            f"{item.menu_item.name} x {item.quantity}"
            for item in order.items.all()
        ])

        return OrderHistoryRecord.objects.create(
            order_id=order.id,
            table_number=order.table.table_number,
            staff_id=order.waiter.id if order.waiter else None,
            items_summary=items_summary,
            total=total
        )

    def get_all_records(self):
        return OrderHistoryRecord.objects.all().order_by("-timestamp")

    def get_records_by_table(self, table_number):
        return OrderHistoryRecord.objects.filter(
            table_number=table_number
        ).order_by("-timestamp")

    def get_top_item(self):
        records = OrderHistoryRecord.objects.all()
        item_counter = Counter()

        for record in records:
            items = record.items_summary.split(", ")
            for item in items:
                item_name = item.split(" x ")[0]
                item_counter[item_name] += 1

        if not item_counter:
            return None

        item_name, count = item_counter.most_common(1)[0]
        return {
            "item_name": item_name,
            "order_count": count
        }