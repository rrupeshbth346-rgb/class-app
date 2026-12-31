import sys
import os
import sqlite3
import hashlib
import secrets
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLineEdit, QPushButton, QLabel, QVBoxLayout,
    QHBoxLayout, QCheckBox, QMessageBox, QStackedWidget, QFormLayout
)
from PyQt6.QtCore import Qt, QSettings


DB_PATH = os.path.join(os.path.dirname(__file__), "students.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            salt TEXT NOT NULL,
            password_hash TEXT NOT NULL,
            fullname TEXT,
            email TEXT
        )
        """
    )
    conn.commit()
    conn.close()


def hash_password(password: str, salt: str) -> str:
    # PBKDF2 with SHA256
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 100_000).hex()


class LoginWidget(QWidget):
    def __init__(self, stack: QStackedWidget):
        super().__init__()
        self.stack = stack
        self.settings = QSettings("StudentApp", "Login")
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        title = QLabel("Student Portal")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:24px;font-weight:600;")

        form = QFormLayout()
        self.username = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Username:", self.username)
        form.addRow("Password:", self.password)

        # Remember and show
        row = QHBoxLayout()
        self.remember = QCheckBox("Remember me")
        self.showpwd = QCheckBox("Show")
        self.showpwd.toggled.connect(self.on_show)
        row.addWidget(self.remember)
        row.addWidget(self.showpwd)

        btn_login = QPushButton("Login")
        btn_login.clicked.connect(self.try_login)
        btn_register = QPushButton("Register")
        btn_register.clicked.connect(lambda: self.stack.setCurrentIndex(1))

        btn_row = QHBoxLayout()
        btn_row.addWidget(btn_login)
        btn_row.addWidget(btn_register)

        layout.addWidget(title)
        layout.addLayout(form)
        layout.addLayout(row)
        layout.addLayout(btn_row)

        self.setLayout(layout)

        # restore
        saved_user = self.settings.value("username", "")
        if saved_user:
            self.username.setText(saved_user)
            self.remember.setChecked(True)

    def on_show(self, checked):
        self.password.setEchoMode(QLineEdit.EchoMode.Normal if checked else QLineEdit.EchoMode.Password)

    def try_login(self):
        user = self.username.text().strip()
        pwd = self.password.text()
        if not user or not pwd:
            QMessageBox.warning(self, "Missing", "Enter username and password")
            return

        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        cur.execute("SELECT salt, password_hash, fullname FROM users WHERE username=?", (user,))
        row = cur.fetchone()
        conn.close()
        if not row:
            QMessageBox.critical(self, "Error", "User not found")
            return
        salt, pw_hash, fullname = row
        if hash_password(pwd, salt) == pw_hash:
            if self.remember.isChecked():
                self.settings.setValue("username", user)
            else:
                self.settings.remove("username")
            QMessageBox.information(self, "Welcome", f"Welcome, {fullname or user}!")
            # For demonstration, clear password and stay
            self.password.clear()
        else:
            QMessageBox.critical(self, "Error", "Incorrect password")


class RegisterWidget(QWidget):
    def __init__(self, stack: QStackedWidget):
        super().__init__()
        self.stack = stack
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        title = QLabel("Create Account")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size:20px;font-weight:600;")

        form = QFormLayout()
        self.username = QLineEdit()
        self.fullname = QLineEdit()
        self.email = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password2 = QLineEdit()
        self.password2.setEchoMode(QLineEdit.EchoMode.Password)

        form.addRow("Username:", self.username)
        form.addRow("Full name:", self.fullname)
        form.addRow("Email:", self.email)
        form.addRow("Password:", self.password)
        form.addRow("Confirm:", self.password2)

        btn_create = QPushButton("Create")
        btn_create.clicked.connect(self.create_account)
        btn_back = QPushButton("Back")
        btn_back.clicked.connect(lambda: self.stack.setCurrentIndex(0))

        row = QHBoxLayout()
        row.addWidget(btn_create)
        row.addWidget(btn_back)

        layout.addWidget(title)
        layout.addLayout(form)
        layout.addLayout(row)
        self.setLayout(layout)

    def create_account(self):
        user = self.username.text().strip()
        pwd = self.password.text()
        pwd2 = self.password2.text()
        if not user or not pwd:
            QMessageBox.warning(self, "Missing", "Username and password required")
            return
        if pwd != pwd2:
            QMessageBox.warning(self, "Mismatch", "Passwords do not match")
            return
        salt = secrets.token_hex(16)
        pw_hash = hash_password(pwd, salt)
        conn = sqlite3.connect(DB_PATH)
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO users (username,salt,password_hash,fullname,email) VALUES (?,?,?,?,?)",
                        (user, salt, pw_hash, self.fullname.text().strip(), self.email.text().strip()))
            conn.commit()
        except sqlite3.IntegrityError:
            QMessageBox.critical(self, "Error", "Username already exists")
            conn.close()
            return
        conn.close()
        QMessageBox.information(self, "Created", "Account created successfully")
        self.stack.setCurrentIndex(0)


def main():
    init_db()
    app = QApplication(sys.argv)
    stack = QStackedWidget()
    login = LoginWidget(stack)
    register = RegisterWidget(stack)
    stack.addWidget(login)
    stack.addWidget(register)
    stack.setFixedSize(420, 320)
    stack.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

   