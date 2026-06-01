from django.urls import path
from restaurant.views import (
    SeedDemoDataView,
    StaffListView,
    TableListView,
    SeatCustomerView,
    ClearTableView,
    MenuListView,
    CreateOrderView,
    OrderListView,
    KitchenQueueView,
    PrepareOrderView,
    CancelOrderView,
    UndoKitchenActionView,
    GenerateBillView,
    HistoryListView,
    TopItemView
)

urlpatterns = [
    path("seed/", SeedDemoDataView.as_view(), name="seed-demo-data"),

    path("staff/", StaffListView.as_view(), name="staff-list"),
    path("tables/", TableListView.as_view(), name="table-list"),
    path("tables/<int:table_id>/seat/", SeatCustomerView.as_view(), name="seat-customer"),
    path("tables/<int:table_id>/clear/", ClearTableView.as_view(), name="clear-table"),

    path("menu/", MenuListView.as_view(), name="menu-list"),

    path("orders/", OrderListView.as_view(), name="order-list"),
    path("orders/create/", CreateOrderView.as_view(), name="create-order"),

    path("kitchen/queue/", KitchenQueueView.as_view(), name="kitchen-queue"),
    path("kitchen/<int:order_id>/prepare/", PrepareOrderView.as_view(), name="prepare-order"),
    path("kitchen/<int:order_id>/cancel/", CancelOrderView.as_view(), name="cancel-order"),
    path("kitchen/undo/", UndoKitchenActionView.as_view(), name="undo-kitchen-action"),

    path("bills/<int:order_id>/generate/", GenerateBillView.as_view(), name="generate-bill"),

    path("history/", HistoryListView.as_view(), name="history-list"),
    path("history/top-item/", TopItemView.as_view(), name="top-item"),
]