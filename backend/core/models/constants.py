TRANSACTION_STATUS = (
    ("p", "کامل"),
    ("d", "در انتظار"),
    ("c", "لغو شده"),
)

SECTION_STATUS = (
    ("in", "موجود"),
    ("low", "موجودی کم"),
    ("out", "ناموجود"),
)

DOCUMENT_TYPE_CHOICES = (
    ("in", "ورود"),
    ("out", "خروج"),
)

TRANSACTION_TYPE_CHOICES = (
    ("in", "ورود"),
    ("out", "خروج"),
    ("transfer_out", "انتقال (مبدا)"),
    ("transfer_in", "انتقال (مقصد)"),
    ("reverse", "برگشت"),
)