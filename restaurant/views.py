from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from restaurant.models import (
    Staff,
    StaffRole,
    RestaurantTable,
    TableStatus,
    MenuItem,
    Order,
    OrderItem,
    OrderStatus
)
from restaurant.serializers import (
    StaffSerializer,
    RestaurantTableSerializer,
    MenuItemSerializer,
    OrderSerializer,
    OrderCreateSerializer,
    BillSerializer,
    OrderHistoryRecordSerializer
)
from restaurant.services.kitchen_commands import (
    PrepareOrderCommand,
    CancelOrderCommand,
    kitchen_queue
)
from restaurant.services.billing import BillingService
from restaurant.services.history_log import OrderHistoryLog


class SeedDemoDataView(APIView):
    def post(self, request):
        Staff.objects.get_or_create(
            full_name="Ali Waiter",
            role=StaffRole.WAITER
        )
        Staff.objects.get_or_create(
            full_name="Hasan Chef",
            role=StaffRole.CHEF
        )
        Staff.objects.get_or_create(
            full_name="Madina Cashier",
            role=StaffRole.CASHIER
        )
        Staff.objects.get_or_create(
            full_name="Manager Akmal",
            role=StaffRole.MANAGER
        )

        for number in range(1, 6):
            RestaurantTable.objects.get_or_create(
                table_number=number,
                defaults={"capacity": 4}
            )

        menu_items = [
            ("Caesar Salad", "STARTER", 25000, False),
            ("Beef Burger", "MAIN", 55000, False),
            ("Chicken Steak", "MAIN", 65000, False),
            ("Cheesecake", "DESSERT", 30000, True),
            ("Fresh Juice", "BEVERAGE", 18000, False),
            ("Family Combo", "COMBO", 150000, False),
        ]

        for name, category, price, contains_allergen in menu_items:
            MenuItem.objects.get_or_create(
                name=name,
                defaults={
                    "category": category,
                    "price": price,
                    "contains_allergen": contains_allergen
                }
            )

        return Response({
            "message": "Demo data created successfully."
        }, status=status.HTTP_201_CREATED)


class StaffListView(APIView):
    def get(self, request):
        staff = Staff.objects.all()
        serializer = StaffSerializer(staff, many=True)
        return Response(serializer.data)


class TableListView(APIView):
    def get(self, request):
        tables = RestaurantTable.objects.all().order_by("table_number")
        serializer = RestaurantTableSerializer(tables, many=True)
        return Response(serializer.data)


class SeatCustomerView(APIView):
    def post(self, request, table_id):
        try:
            table = RestaurantTable.objects.get(id=table_id)
            table.seat_customer()
            serializer = RestaurantTableSerializer(table)
            return Response(serializer.data)
        except RestaurantTable.DoesNotExist:
            return Response(
                {"error": "Table not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class ClearTableView(APIView):
    def post(self, request, table_id):
        try:
            table = RestaurantTable.objects.get(id=table_id)
            table.status = TableStatus.FREE
            table.save()
            serializer = RestaurantTableSerializer(table)
            return Response(serializer.data)
        except RestaurantTable.DoesNotExist:
            return Response(
                {"error": "Table not found."},
                status=status.HTTP_404_NOT_FOUND
            )


class MenuListView(APIView):
    def get(self, request):
        menu = MenuItem.objects.filter(is_available=True).order_by("category", "name")
        serializer = MenuItemSerializer(menu, many=True)
        return Response(serializer.data)


class CreateOrderView(APIView):
    def post(self, request):
        serializer = OrderCreateSerializer(data=request.data)

        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        table_id = serializer.validated_data["table_id"]
        waiter_id = serializer.validated_data["waiter_id"]
        items_data = serializer.validated_data["items"]

        try:
            table = RestaurantTable.objects.get(id=table_id)
            waiter = Staff.objects.get(id=waiter_id)

            if waiter.role != StaffRole.WAITER:
                return Response(
                    {"error": "Only waiter can create an order."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            if table.status not in [TableStatus.OCCUPIED, TableStatus.RESERVED]:
                return Response(
                    {"error": "Table must be occupied or reserved before placing an order."},
                    status=status.HTTP_400_BAD_REQUEST
                )

            order = Order.objects.create(
                table=table,
                waiter=waiter,
                status=OrderStatus.QUEUED
            )

            for item_data in items_data:
                menu_item = MenuItem.objects.get(id=item_data["menu_item_id"])

                if not menu_item.is_available:
                    raise ValueError(f"{menu_item.name} is not available.")

                OrderItem.objects.create(
                    order=order,
                    menu_item=menu_item,
                    quantity=item_data["quantity"],
                    special_note=item_data.get("special_note", "")
                )

            response_serializer = OrderSerializer(order)
            return Response(response_serializer.data, status=status.HTTP_201_CREATED)

        except RestaurantTable.DoesNotExist:
            return Response(
                {"error": "Table not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Staff.DoesNotExist:
            return Response(
                {"error": "Waiter not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except MenuItem.DoesNotExist:
            return Response(
                {"error": "Menu item not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class OrderListView(APIView):
    def get(self, request):
        orders = Order.objects.all().order_by("-created_at")
        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)


class KitchenQueueView(APIView):
    def get(self, request):
        orders = Order.objects.filter(
            status__in=[
                OrderStatus.QUEUED,
                OrderStatus.PREPARING
            ]
        ).order_by("created_at")

        serializer = OrderSerializer(orders, many=True)
        return Response(serializer.data)


class PrepareOrderView(APIView):
    def post(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
            command = PrepareOrderCommand(order)
            updated_order = kitchen_queue.execute_command(command)
            serializer = OrderSerializer(updated_order)
            return Response({
                "message": "Order preparation started.",
                "order": serializer.data
            })
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class CancelOrderView(APIView):
    def post(self, request, order_id):
        try:
            order = Order.objects.get(id=order_id)
            command = CancelOrderCommand(order)
            updated_order = kitchen_queue.execute_command(command)
            serializer = OrderSerializer(updated_order)
            return Response({
                "message": "Order cancelled.",
                "order": serializer.data
            })
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class UndoKitchenActionView(APIView):
    def post(self, request):
        try:
            updated_order = kitchen_queue.undo_last_action()
            serializer = OrderSerializer(updated_order)
            return Response({
                "message": "Last kitchen action has been undone.",
                "order": serializer.data
            })
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class GenerateBillView(APIView):
    def post(self, request, order_id):
        strategy_name = request.data.get("strategy", "standard")

        try:
            order = Order.objects.get(id=order_id)
            billing_service = BillingService()
            bill = billing_service.generate_bill(order, strategy_name)
            serializer = BillSerializer(bill)

            return Response({
                "message": "Bill generated successfully.",
                "pricing_strategy": strategy_name,
                "bill": serializer.data
            })
        except Order.DoesNotExist:
            return Response(
                {"error": "Order not found."},
                status=status.HTTP_404_NOT_FOUND
            )
        except ValueError as error:
            return Response(
                {"error": str(error)},
                status=status.HTTP_400_BAD_REQUEST
            )


class HistoryListView(APIView):
    def get(self, request):
        history_log = OrderHistoryLog()
        table_number = request.query_params.get("table")

        if table_number:
            records = history_log.get_records_by_table(table_number)
        else:
            records = history_log.get_all_records()

        serializer = OrderHistoryRecordSerializer(records, many=True)
        return Response(serializer.data)


class TopItemView(APIView):
    def get(self, request):
        history_log = OrderHistoryLog()
        top_item = history_log.get_top_item()

        if not top_item:
            return Response({
                "message": "No history records found."
            })

        return Response(top_item)