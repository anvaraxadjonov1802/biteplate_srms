from django.db import models
from django.utils import timezone


class StaffRole(models.TextChoices):
    WAITER = "WAITER", "Waiter"
    CHEF = "CHEF", "Chef"
    CASHIER = "CASHIER", "Cashier"
    MANAGER = "MANAGER", "Manager"


class TableStatus(models.TextChoices):
    FREE = "FREE", "Free"
    RESERVED = "RESERVED", "Reserved"
    OCCUPIED = "OCCUPIED", "Occupied"
    AWAITING_BILL = "AWAITING_BILL", "Awaiting Bill"
    CLEARED = "CLEARED", "Cleared"


class OrderStatus(models.TextChoices):
    NEW = "NEW", "New"
    QUEUED = "QUEUED", "Queued"
    PREPARING = "PREPARING", "Preparing"
    CANCELLED = "CANCELLED", "Cancelled"
    SERVED = "SERVED", "Served"
    PAID = "PAID", "Paid"


class MenuCategory(models.TextChoices):
    STARTER = "STARTER", "Starter"
    MAIN = "MAIN", "Main Course"
    DESSERT = "DESSERT", "Dessert"
    BEVERAGE = "BEVERAGE", "Beverage"
    COMBO = "COMBO", "Combo Meal"


class Staff(models.Model):
    full_name = models.CharField(max_length=120)
    role = models.CharField(max_length=20, choices=StaffRole.choices)

    def __str__(self):
        return f"{self.full_name} ({self.role})"


class RestaurantTable(models.Model):
    table_number = models.PositiveIntegerField(unique=True)
    capacity = models.PositiveIntegerField(default=4)
    status = models.CharField(
        max_length=20,
        choices=TableStatus.choices,
        default=TableStatus.FREE
    )

    def seat_customer(self):
        if self.status != TableStatus.FREE:
            raise ValueError("Table is not free.")
        self.status = TableStatus.OCCUPIED
        self.save()

    def clear_table(self):
        self.status = TableStatus.CLEARED
        self.save()

    def __str__(self):
        return f"Table {self.table_number} - {self.status}"


class MenuItem(models.Model):
    name = models.CharField(max_length=120)
    category = models.CharField(max_length=20, choices=MenuCategory.choices)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    contains_allergen = models.BooleanField(default=False)
    is_available = models.BooleanField(default=True)

    def get_price(self):
        return self.price

    def __str__(self):
        return f"{self.name} - {self.price}"


class Order(models.Model):
    table = models.ForeignKey(RestaurantTable, on_delete=models.CASCADE, related_name="orders")
    waiter = models.ForeignKey(Staff, on_delete=models.SET_NULL, null=True, related_name="orders")
    status = models.CharField(
        max_length=20,
        choices=OrderStatus.choices,
        default=OrderStatus.NEW
    )
    created_at = models.DateTimeField(default=timezone.now)

    def total_amount(self):
        return sum(item.subtotal() for item in self.items.all())

    def __str__(self):
        return f"Order #{self.id} - Table {self.table.table_number}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name="items")
    menu_item = models.ForeignKey(MenuItem, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    special_note = models.CharField(max_length=255, blank=True)

    def subtotal(self):
        return self.menu_item.price * self.quantity

    def __str__(self):
        return f"{self.menu_item.name} x {self.quantity}"


class Bill(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE, related_name="bill")
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"Bill for Order #{self.order.id} - Total {self.total}"


class OrderHistoryRecord(models.Model):
    order_id = models.PositiveIntegerField()
    table_number = models.PositiveIntegerField()
    staff_id = models.PositiveIntegerField(null=True)
    items_summary = models.TextField()
    total = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"History Order #{self.order_id}"