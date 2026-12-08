
from pathlib import Path
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

DATA_DIR = Path(__file__).resolve().parent

PRODUCTS_FILE = DATA_DIR / "products.xlsx"
CART_FILE = DATA_DIR / "cart.xlsx"

PRODUCTS = [
    ["NT001", "NovaTech Wireless Headphones", "Audio",
     "Wireless headphones with noise isolation", 2499, 5, True],
    ["NT002", "NovaTech Mechanical Keyboard", "Accessories",
     "Mechanical keyboard with backlighting", 3499, 10, True],
    ["NT003", "NovaTech Wireless Mouse", "Accessories",
     "Ergonomic wireless mouse", 999, 15, True],
    ["NT004", "NovaTech 27-inch Monitor", "Displays",
     "Full HD 27-inch computer monitor", 12999, 8, True],
    ["NT005", "NovaTech Bluetooth Speaker", "Audio",
     "Portable Bluetooth speaker", 1799, 12, True],
    ["NT006", "NovaTech HD Webcam", "Accessories",
     "High-definition USB webcam", 2299, 7, True],
    ["NT007", "NovaTech USB-C Hub", "Accessories",
     "Multi-port USB-C connectivity hub", 1499, 20, True],
    ["NT008", "NovaTech Laptop Stand", "Accessories",
     "Adjustable aluminium laptop stand", 1299, 10, True],
]

PRODUCT_HEADERS = [
    "product_id",
    "product_name",
    "category",
    "description",
    "unit_price_inr",
    "stock_quantity",
    "is_active",
]

CART_HEADERS = [
    "customer_id",
    "product_id",
    "product_name",
    "quantity",
    "unit_price_inr",
    "line_total_inr",
]


def format_worksheet(worksheet):
    header_fill = PatternFill(
        fill_type="solid",
        fgColor="C9A45C"
    )

    for cell in worksheet[1]:
        cell.font = Font(bold=True, color="171717")
        cell.fill = header_fill
        cell.alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

    worksheet.freeze_panes = "A2"
    worksheet.auto_filter.ref = worksheet.dimensions
    worksheet.sheet_view.showGridLines = False

    for column in worksheet.columns:
        max_length = max(
            len(str(cell.value or ""))
            for cell in column
        )
        column_letter = get_column_letter(column[0].column)
        worksheet.column_dimensions[column_letter].width = min(
            max(max_length + 3, 15), 45
        )


def create_products_workbook():
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Products"

    worksheet.append(PRODUCT_HEADERS)

    for product in PRODUCTS:
        worksheet.append(product)

    for row in range(2, worksheet.max_row + 1):
        worksheet.cell(row, 5).number_format = '"₹"#,##0.00'
        worksheet.cell(row, 7).alignment = Alignment(
            horizontal="center"
        )

    format_worksheet(worksheet)
    workbook.save(PRODUCTS_FILE)


def create_cart_workbook():
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Cart"

    worksheet.append(CART_HEADERS)

    format_worksheet(worksheet)
    workbook.save(CART_FILE)


def verify_workbooks():
    products_workbook = load_workbook(
        PRODUCTS_FILE,
        read_only=True,
        data_only=True
    )

    products_sheet = products_workbook["Products"]
    product_count = products_sheet.max_row - 1

    cart_workbook = load_workbook(
        CART_FILE,
        read_only=True,
        data_only=True
    )

    cart_sheet = cart_workbook["Cart"]
    cart_headers = [
        cell.value
        for cell in next(cart_sheet.iter_rows(max_row=1))
    ]

    print("\nNOVATECH DATA VERIFICATION")
    print("--------------------------")
    print(f"Products workbook: {PRODUCTS_FILE.name}")
    print(f"Products available: {product_count}")
    print(f"Cart workbook: {CART_FILE.name}")
    print(f"Cart columns: {len(cart_headers)}")
    print("Initial cart records: 0")

    products_workbook.close()
    cart_workbook.close()

    assert product_count == 8
    assert len(cart_headers) == 6

    print("\nSUCCESS: Both Excel workbooks are ready!")


def main():
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    create_products_workbook()
    create_cart_workbook()
    verify_workbooks()


if __name__ == "__main__":
    main()
