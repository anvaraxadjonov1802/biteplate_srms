from rest_framework import serializers
from restaurant.models import (
    Staff,
    RestaurantTable,
    MenuItem,
    Order,
    OrderItem,
    Bill,
    OrderHistoryRecord
)


class StaffSerializer(serializers.ModelSerializer):
    class Meta:
        model = Staff
        fields = "__all__"


class RestaurantTableSerializer(serializers.ModelSerializer):
    class Meta:
        model = RestaurantTable
        fields = "__all__"


class MenuItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = MenuItem
        fields = "__all__"


class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.CharField(source="menu_item.name", read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = OrderItem
        fields = [
            "id",
            "menu_item",
            "menu_item_name",
            "quantity",
            "special_note",
            "subtotal"
        ]

    def get_subtotal(self, obj):
        return obj.subtotal()


class OrderCreateItemSerializer(serializers.Serializer):
    menu_item_id = serializers.IntegerField()
    quantity = serializers.IntegerField(min_value=1)
    special_note = serializers.CharField(required=False, allow_blank=True)


class OrderCreateSerializer(serializers.Serializer):
    table_id = serializers.IntegerField()
    waiter_id = serializers.IntegerField()
    items = OrderCreateItemSerializer(many=True)


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    total_amount = serializers.SerializerMethodField()
    table_number = serializers.IntegerField(source="table.table_number", read_only=True)
    waiter_name = serializers.CharField(source="waiter.full_name", read_only=True)

    class Meta:
        model = Order
        fields = [
            "id",
            "table",
            "table_number",
            "waiter",
            "waiter_name",
            "status",
            "created_at",
            "items",
            "total_amount"
        ]

    def get_total_amount(self, obj):
        return obj.total_amount()


class BillSerializer(serializers.ModelSerializer):
    order_id = serializers.IntegerField(source="order.id", read_only=True)

    class Meta:
        model = Bill
        fields = [
            "id",
            "order_id",
            "subtotal",
            "discount",
            "tax",
            "total",
            "created_at"
        ]


class OrderHistoryRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderHistoryRecord
        fields = "__all__"