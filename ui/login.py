from PyQt5.QtWidgets import QDialog, QVBoxLayout, QLineEdit, QPushButton, QLabel, QMessageBox
from controllers.auth import AuthController

class LoginWindow(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("NetworkManager - Login")
        self.setFixedSize(300, 200)
        self.auth_controller = AuthController()
        
        layout = QVBoxLayout()
        
        self.lbl_info = QLabel("Please sign in")
        self.username = QLineEdit(self)
        self.username.setPlaceholderText("Username")
        self.password = QLineEdit(self)
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        
        self.login_btn = QPushButton("Login", self)
        self.login_btn.clicked.connect(self.handle_login)
        
        layout.addWidget(self.lbl_info)
        layout.addWidget(self.username)
        layout.addWidget(self.password)
        layout.addWidget(self.login_btn)
        self.setLayout(layout)

    def handle_login(self):
        user = self.username.text()
        pwd = self.password.text()
        
        if self.auth_controller.login(user, pwd):
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Invalid credentials")
