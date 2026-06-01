from restaurant.models import Bill, OrderStatus, TableStatus
from restaurant.services.pricing import PricingContext, get_pricing_strategy
from restaurant.services.history_log import OrderHistoryLog


class BillingService:
    def generate_bill(self, order, strategy_name="standard"):
        if order.status == OrderStatus.CANCELLED:
            raise ValueError("Cannot generate bill for cancelled order.")

        if not order.items.exists():
            raise ValueError("Cannot generate bill for empty order.")

        strategy = get_pricing_strategy(strategy_name)
        pricing_context = PricingContext(strategy)
        pricing_result = pricing_context.calculate_total(order)

        bill, created = Bill.objects.update_or_create(
            order=order,
            defaults={
                "subtotal": pricing_result["subtotal"],
                "discount": pricing_result["discount"],
                "tax": pricing_result["tax"],
                "total": pricing_result["total"],
            }
        )

        order.status = OrderStatus.PAID
        order.save()

        order.table.status = TableStatus.AWAITING_BILL
        order.table.save()

        history_log = OrderHistoryLog()
        history_log.add_record(order, bill.total)

        return bill