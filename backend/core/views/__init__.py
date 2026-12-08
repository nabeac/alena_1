# ---------------- Home / Dashboard ----------------

from .dashboard import DashboardView

# ---------------- Product ----------------
from .unit import (
    UnitListView,
    UnitCreateView,
    UnitUpdateView,
    UnitDeleteView,
)
from .category import (
    CategoryListView,
    CategoryCreateView,
    CategoryUpdateView,
    CategoryDeleteView,
)
from .product import (
    ProductListView,
    ProductCreateView,
    ProductUpdateView,
    ProductDeleteView,
)

# ---------------- Warehouse ----------------
from .warehouse import (
    WarehouseListView,
    WarehouseCreateView,
    WarehouseUpdateView,
    WarehouseDeleteView,
    WarehouseSectionListView,
    WarehouseSectionCreateView,
    WarehouseSectionUpdateView,
    WarehouseSectionDeleteView,
)

# ---------------- Stock documents ----------------
from .stock_document import (
    InOutDocumentListView,
    InOutDocumentCreateView,
    InOutDocumentUpdateView,
    InOutDocumentDetailView,
    InOutDocumentPostView,
    InOutDocumentCancelView,
    InOutDocumentDeleteView,
    TransferDocumentListView,
    TransferDocumentCreateView,
    TransferDocumentUpdateView,
    TransferDocumentDetailView,
    TransferDocumentPostView,
    TransferDocumentCancelView,
    TransferDocumentDeleteView,
)

# ---------------- Inventory / Transactions ----------------
from .inventory import (
    InventoryListView,
    InventoryExportExcelView,
    ProductInventoryDetailView,
)
from .transaction import TransactionListView

# ---------------- Reports / Import ----------------
from .reports import (
    InOutReportView,
    TransferReportView,
    ProductMovementReportView,
)
from .import_products import ProductImportView