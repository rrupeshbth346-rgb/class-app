import sys
from datetime import datetime

from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QLabel,
    QLineEdit,
    QSpinBox,
    QDoubleSpinBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTextEdit,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QMessageBox,
)


class BillingWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle(" Billing Software")
        self.setMinimumSize(450, 350)
        self.invoice_number = datetime.now().strftime("INV%Y%m%d%H%M%S")
        self.setup_ui()

    def setup_ui(self): 
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QVBoxLayout(central_widget)

        self.create_header(main_layout)
        self.create_product_entry(main_layout)
        self.create_table(main_layout)
        self.create_summary(main_layout)
        self.create_preview(main_layout)
        self.create_actions()

    def create_header(self, layout):
        header_layout = QGridLayout()

        header_layout.addWidget(QLabel("Invoice Number:"), 0, 0)
        self.invoice_edit = QLineEdit(self.invoice_number)
        self.invoice_edit.setReadOnly(True)
        header_layout.addWidget(self.invoice_edit, 0, 1)

        header_layout.addWidget(QLabel("Date:"), 0, 2)
        self.date_edit = QLineEdit(QDate.currentDate().toString("yyyy-MM-dd"))
        self.date_edit.setReadOnly(True)
        header_layout.addWidget(self.date_edit, 0, 3)

        header_layout.addWidget(QLabel("Customer Name:"), 1, 0)
        self.customer_name = QLineEdit()
        header_layout.addWidget(self.customer_name, 1, 1)

        header_layout.addWidget(QLabel("Customer Phone:"), 1, 2)
        self.customer_phone = QLineEdit()
        header_layout.addWidget(self.customer_phone, 1, 3)

        layout.addLayout(header_layout)

    def create_product_entry(self, layout):
        product_layout = QHBoxLayout()

        product_layout.addWidget(QLabel("Item Description:"))
        self.item_description = QLineEdit()
        product_layout.addWidget(self.item_description)

        product_layout.addWidget(QLabel("Quantity:"))
        self.quantity_spin = QSpinBox()
        self.quantity_spin.setMinimum(1)
        self.quantity_spin.setMaximum(1000)
        product_layout.addWidget(self.quantity_spin)

        product_layout.addWidget(QLabel("Unit Price:"))
        self.unit_price_spin = QDoubleSpinBox()
        self.unit_price_spin.setMinimum(0.01)
        self.unit_price_spin.setMaximum(1000000.00)
        self.unit_price_spin.setDecimals(2)
        product_layout.addWidget(self.unit_price_spin)

        add_button = QPushButton("Add Item")
        add_button.clicked.connect(self.add_item)
        product_layout.addWidget(add_button)

        remove_button = QPushButton("Remove Selected")
        remove_button.clicked.connect(self.remove_selected_item)
        product_layout.addWidget(remove_button)

        layout.addLayout(product_layout)

    def create_table(self, layout):
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["Description", "Quantity", "Unit Price", "Total"])
        self.table.setColumnWidth(0, 380)
        self.table.setColumnWidth(1, 100)
        self.table.setColumnWidth(2, 120)
        self.table.setColumnWidth(3, 120)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        layout.addWidget(self.table)

    def create_summary(self, layout):
        summary_layout = QGridLayout()

        summary_layout.addWidget(QLabel("Subtotal:"), 0, 0)
        self.subtotal_edit = QLineEdit("0.00")
        self.subtotal_edit.setReadOnly(True)
        summary_layout.addWidget(self.subtotal_edit, 0, 1)

        summary_layout.addWidget(QLabel("Discount (%):"), 0, 2)
        self.discount_spin = QDoubleSpinBox()
        self.discount_spin.setSuffix(" %")
        self.discount_spin.setDecimals(2)
        self.discount_spin.valueChanged.connect(self.update_totals)
        summary_layout.addWidget(self.discount_spin, 0, 3)

        summary_layout.addWidget(QLabel("Tax (%):"), 1, 0)
        self.tax_spin = QDoubleSpinBox()
        self.tax_spin.setSuffix(" %")
        self.tax_spin.setDecimals(2)
        self.tax_spin.setValue(5.00)
        self.tax_spin.valueChanged.connect(self.update_totals)
        summary_layout.addWidget(self.tax_spin, 1, 1)

        summary_layout.addWidget(QLabel("Grand Total:"), 1, 2)
        self.total_edit = QLineEdit("0.00")
        self.total_edit.setReadOnly(True)
        summary_layout.addWidget(self.total_edit, 1, 3)

        buttons_layout = QHBoxLayout()
        calculate_button = QPushButton("Calculate Total")
        calculate_button.clicked.connect(self.update_totals)
        buttons_layout.addWidget(calculate_button)

        clear_button = QPushButton("Clear All")
        clear_button.clicked.connect(self.clear_all)
        buttons_layout.addWidget(clear_button)

        summary_layout.addLayout(buttons_layout, 2, 0, 1, 4)

        layout.addLayout(summary_layout)

    def create_preview(self, layout):
        layout.addWidget(QLabel("Bill Preview:"))
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        layout.addWidget(self.preview)

        generate_button = QPushButton("Generate Bill Preview")
        generate_button.clicked.connect(self.generate_preview)
        layout.addWidget(generate_button, alignment=Qt.AlignmentFlag.AlignRight)

    def create_actions(self):
        save_action = QAction("Save Bill", self)
        save_action.triggered.connect(self.save_bill)
        self.menuBar().addAction(save_action)

        exit_action = QAction("Exit", self)
        exit_action.triggered.connect(self.close)
        self.menuBar().addAction(exit_action)

    def add_item(self):
        description = self.item_description.text().strip()
        if not description:
            QMessageBox.warning(self, "Input Error", "Enter an item description.")
            return

        quantity = self.quantity_spin.value()
        unit_price = self.unit_price_spin.value()
        total = quantity * unit_price

        row = self.table.rowCount()
        self.table.insertRow(row)
        self.table.setItem(row, 0, QTableWidgetItem(description))
        self.table.setItem(row, 1, QTableWidgetItem(str(quantity)))
        self.table.setItem(row, 2, QTableWidgetItem(f"{unit_price:.2f}"))
        self.table.setItem(row, 3, QTableWidgetItem(f"{total:.2f}"))

        self.item_description.clear()
        self.quantity_spin.setValue(1)
        self.unit_price_spin.setValue(0.00)
        self.update_totals()

    def remove_selected_item(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            QMessageBox.information(self, "Remove Item", "Select a row to remove.")
            return
        for index in sorted(selected, reverse=True):
            self.table.removeRow(index.row())
        self.update_totals()

    def update_totals(self):
        subtotal = 0.0
        for row in range(self.table.rowCount()):
            total_item = float(self.table.item(row, 3).text())
            subtotal += total_item

        self.subtotal_edit.setText(f"{subtotal:.2f}")

        discount_rate = self.discount_spin.value() / 100.0
        tax_rate = self.tax_spin.value() / 100.0
        discount_value = subtotal * discount_rate
        taxed = (subtotal - discount_value) * tax_rate
        total = subtotal - discount_value + taxed

        self.total_edit.setText(f"{total:.2f}")

    def generate_preview(self):
        invoice = [
            f"Invoice: {self.invoice_edit.text()}",
            f"Date: {self.date_edit.text()}",
            f"Customer: {self.customer_name.text().strip()}",
            f"Phone: {self.customer_phone.text().strip()}",
            "\nItems:",
        ]

        for row in range(self.table.rowCount()):
            desc = self.table.item(row, 0).text()
            qty = self.table.item(row, 1).text()
            price = self.table.item(row, 2).text()
            total = self.table.item(row, 3).text()
            invoice.append(f"  {desc} | Qty: {qty} | Price: {price} | Total: {total}")

        invoice.append(f"\nSubtotal: {self.subtotal_edit.text()}")
        invoice.append(f"Discount: {self.discount_spin.value():.2f}%")
        invoice.append(f"Tax: {self.tax_spin.value():.2f}%")
        invoice.append(f"Grand Total: {self.total_edit.text()}")

        self.preview.setText("\n".join(invoice))

    def save_bill(self):
        self.update_totals()
        self.generate_preview()
        filename = f"bill_{self.invoice_number}.txt"
        try:
            with open(filename, "w", encoding="utf-8") as file:
                file.write(self.preview.toPlainText())
            QMessageBox.information(self, "Save Bill", f"Saved bill as {filename}")
        except Exception as error:
            QMessageBox.critical(self, "Save Error", f"Could not save bill.\n{error}")

    def clear_all(self):
        self.table.setRowCount(0)
        self.item_description.clear()
        self.quantity_spin.setValue(1)
        self.unit_price_spin.setValue(0.00)
        self.customer_name.clear()
        self.customer_phone.clear()
        self.discount_spin.setValue(0.00)
        self.tax_spin.setValue(5.00)
        self.subtotal_edit.setText("0.00")
        self.total_edit.setText("0.00")
        self.preview.clear()
        self.invoice_number = datetime.now().strftime("INV%Y%m%d%H%M%S")
        self.invoice_edit.setText(self.invoice_number)


def main():
    app = QApplication(sys.argv)
    window = BillingWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
