from django.urls import path

from . import views


app_name = "core"


urlpatterns = [
    # ------------------------------------------------ Home / Dashboard
    path("", views.DashboardView.as_view(), name="dashboard"),


    # ------------------------------------------------ Units
    path("units/", views.UnitListView.as_view(), name="unit_list"),
    path("units/create/", views.UnitCreateView.as_view(), name="unit_create"),
    path("units/<int:unit_id>/update/", views.UnitUpdateView.as_view(), name="unit_update"),
    path("units/<int:unit_id>/delete/", views.UnitDeleteView.as_view(), name="unit_delete"),

    # ------------------------------------------------ Categories
    path("categories/", views.CategoryListView.as_view(), name="category_list"),
    path("categories/create/", views.CategoryCreateView.as_view(), name="category_create"),
    path("categories/<int:category_id>/update/", views.CategoryUpdateView.as_view(), name="category_update"),
    path("categories/<int:category_id>/delete/", views.CategoryDeleteView.as_view(), name="category_delete"),

    # ------------------------------------------------ Products
    path("products/", views.ProductListView.as_view(), name="product_list"),
    path("products/create/", views.ProductCreateView.as_view(), name="product_create"),
    path("products/<int:product_id>/update/", views.ProductUpdateView.as_view(), name="product_update"),
    path("products/<int:product_id>/delete/", views.ProductDeleteView.as_view(), name="product_delete"),

    # ------------------------------------------------ Warehouses
    path("warehouses/", views.WarehouseListView.as_view(), name="warehouse_list"),
    path("warehouses/create/", views.WarehouseCreateView.as_view(), name="warehouse_create"),
    path("warehouses/<int:warehouse_id>/update/", views.WarehouseUpdateView.as_view(), name="warehouse_update"),
    path("warehouses/<int:warehouse_id>/delete/", views.WarehouseDeleteView.as_view(), name="warehouse_delete"),

    # ------------------------------------------------ Warehouse sections
    path(
        "warehouses/<int:warehouse_id>/sections/",
        views.WarehouseSectionListView.as_view(),
        name="warehouse_section_list",
    ),
    path(
        "warehouses/<int:warehouse_id>/sections/create/",
        views.WarehouseSectionCreateView.as_view(),
        name="warehouse_section_create",
    ),
    path(
        "sections/<int:section_id>/update/",
        views.WarehouseSectionUpdateView.as_view(),
        name="warehouse_section_update",
    ),
    path(
        "sections/<int:section_id>/delete/",
        views.WarehouseSectionDeleteView.as_view(),
        name="warehouse_section_delete",
    ),

    # ------------------------------------------------ In/Out documents
    path("inout/", views.InOutDocumentListView.as_view(), name="inout_list"),
    path("inout/create/", views.InOutDocumentCreateView.as_view(), name="inout_create"),
    path("inout/<int:document_id>/", views.InOutDocumentDetailView.as_view(), name="inout_detail"),
    path("inout/<int:document_id>/update/", views.InOutDocumentUpdateView.as_view(), name="inout_update"),
    path("inout/<int:document_id>/post/", views.InOutDocumentPostView.as_view(), name="inout_post"),
    path("inout/<int:document_id>/cancel/", views.InOutDocumentCancelView.as_view(), name="inout_cancel"),
    path("inout/<int:document_id>/delete/", views.InOutDocumentDeleteView.as_view(), name="inout_delete"),

    # ------------------------------------------------ Transfer documents
    path("transfer/", views.TransferDocumentListView.as_view(), name="transfer_list"),
    path("transfer/create/", views.TransferDocumentCreateView.as_view(), name="transfer_create"),
    path("transfer/<int:document_id>/", views.TransferDocumentDetailView.as_view(), name="transfer_detail"),
    path("transfer/<int:document_id>/update/", views.TransferDocumentUpdateView.as_view(), name="transfer_update"),
    path("transfer/<int:document_id>/post/", views.TransferDocumentPostView.as_view(), name="transfer_post"),
    path("transfer/<int:document_id>/cancel/", views.TransferDocumentCancelView.as_view(), name="transfer_cancel"),
    path("transfer/<int:document_id>/delete/", views.TransferDocumentDeleteView.as_view(), name="transfer_delete"),

    # ------------------------------------------------ Inventory
    path("inventory/", views.InventoryListView.as_view(), name="inventory_list"),
    path("inventory/export/", views.InventoryExportExcelView.as_view(), name="inventory_export"),
    path(
        "inventory/product/<int:product_id>/",
        views.ProductInventoryDetailView.as_view(),
        name="product_inventory",
    ),

    # ------------------------------------------------ Transactions
    path("transactions/", views.TransactionListView.as_view(), name="transaction_list"),

    # ------------------------------------------------ Reports
    path("reports/inout/", views.InOutReportView.as_view(), name="report_inout"),
    path("reports/transfer/", views.TransferReportView.as_view(), name="report_transfer"),
    path(
        "reports/product/<int:product_id>/movement/",
        views.ProductMovementReportView.as_view(),
        name="report_product_movement",
    ),

    # ------------------------------------------------ Import
    path("import/products/", views.ProductImportView.as_view(), name="import_products"),
]