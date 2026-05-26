import json
import os
import re
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QMessageBox, QComboBox,
                             QProgressBar, QFrame, QGraphicsDropShadowEffect)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor, QPalette, QLinearGradient, QFont


class LoginRegisterDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.db_file = "user_registry.json"
        self.authenticated_user = None
        self.gradient_step = 0
        self.init_db()
        self.init_ui()
        self.setup_animation()

    def init_db(self):
        if not os.path.exists(self.db_file):
            with open(self.db_file, "w", encoding="utf-8") as f:
                json.dump({"admin": {"password": "Admin@Cluster123", "role": "系统管理员"}}, f)

    def init_ui(self):
        self.setWindowTitle("系统安全验证中心")
        self.setFixedSize(480, 560)
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Dialog)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        container = QFrame(self)
        container.setObjectName("Container")
        container.setGeometry(10, 10, 460, 540)

        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(15)
        shadow.setColor(QColor(0, 0, 0, 120))
        shadow.setOffset(0, 5)
        container.setGraphicsEffect(shadow)

        layout = QVBoxLayout(container)
        layout.setContentsMargins(35, 40, 35, 40)
        layout.setSpacing(15)

        title_label = QLabel("ROUTE ENGINE")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #FFFFFF; letter-spacing: 2px;")
        layout.addWidget(title_label)

        subtitle = QLabel("外卖平台路径配置系统 · 凭证鉴权")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #E0E0E0; font-size: 12px;")
        layout.addWidget(subtitle)

        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: rgba(255,255,255,40); max-height: 1px;")
        layout.addWidget(line)

        layout.addWidget(QLabel("安全账户名称"))
        self.username_input = QLineEdit()
        self.username_input.setText("admin")
        self.username_input.setPlaceholderText("请输入内部合规账号")
        layout.addWidget(self.username_input)

        layout.addWidget(QLabel("安全认证密钥"))
        self.password_input = QLineEdit()
        self.password_input.setText("Admin@Cluster123")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setPlaceholderText("请输入认证密码")
        self.password_input.textChanged.connect(self.audit_password_strength)
        layout.addWidget(self.password_input)

        self.strength_bar = QProgressBar()
        self.strength_bar.setMaximum(100)
        self.strength_bar.setValue(0)
        self.strength_bar.setTextVisible(False)
        self.strength_bar.setFixedHeight(4)
        layout.addWidget(self.strength_bar)

        layout.addWidget(QLabel("资源调度角色绑定"))
        self.role_box = QComboBox()
        self.role_box.addItems(["区域调度员", "系统管理员", "运力审计员"])
        layout.addWidget(self.role_box)

        layout.addSpacing(15)

        self.login_btn = QPushButton("初始化安全会话")
        self.register_btn = QPushButton("注册受控新账户")
        self.close_btn = QPushButton("退出控制台")

        layout.addWidget(self.login_btn)
        layout.addWidget(self.register_btn)
        layout.addWidget(self.close_btn)

        self.login_btn.clicked.connect(self.handle_login)
        self.register_btn.clicked.connect(self.handle_register)
        self.close_btn.clicked.connect(self.reject)

        container.setStyleSheet("""
            QFrame#Container {
                background-color: #1E1E2F;
                border-radius: 12px;
                border: 1px solid #3A3A55;
            }
            QLabel {
                color: #A0A0C0;
                font-size: 13px;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #2A2A40;
                border: 1px solid #3A3A55;
                border-radius: 6px;
                padding: 10px;
                color: #FFFFFF;
                font-size: 14px;
            }
            QLineEdit:focus {
                border: 1px solid #5C5CFF;
                background-color: #2D2D4A;
            }
            QComboBox {
                background-color: #2A2A40;
                border: 1px solid #3A3A55;
                border-radius: 6px;
                padding: 8px;
                color: #FFFFFF;
            }
            QPushButton {
                background-color: #3A3A55;
                color: #FFFFFF;
                border: none;
                border-radius: 6px;
                padding: 12px;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #4A4A6A;
            }
            QPushButton#LoginBtn {
                background-color: #4F46E5;
            }
            QPushButton#LoginBtn:hover {
                background-color: #4338CA;
            }
        """)
        self.login_btn.setObjectName("LoginBtn")

    def setup_animation(self):
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.trigger_background_pulse)
        self.timer.start(60)

    def trigger_background_pulse(self):
        self.gradient_step += 1
        if self.gradient_step > 360:
            self.gradient_step = 0
        self.update()

    def paintEvent(self, event):
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        c1 = QColor.fromHsv((self.gradient_step) % 360, 120, 40)
        c2 = QColor.fromHsv((self.gradient_step + 60) % 360, 140, 20)
        gradient.setColorAt(0, c1)
        gradient.setColorAt(1, c2)

        palette = QPalette()
        palette.setBrush(QPalette.ColorRole.Window, gradient)
        self.setPalette(palette)

    def audit_password_strength(self, text):
        score = 0
        if len(text) >= 8: score += 25
        if re.search(r"[A-Z]", text): score += 25
        if re.search(r"[0-9]", text): score += 25
        if re.search(r"[_@#$%^&+=!]", text): score += 25

        self.strength_bar.setValue(score)
        if score < 50:
            self.strength_bar.setStyleSheet("QProgressBar::chunk { background-color: #EF4444; }")
        elif score < 100:
            self.strength_bar.setStyleSheet("QProgressBar::chunk { background-color: #F59E0B; }")
        else:
            self.strength_bar.setStyleSheet("QProgressBar::chunk { background-color: #10B981; }")

    def handle_login(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()

        if not os.path.exists(self.db_file):
            self.init_db()

        with open(self.db_file, "r", encoding="utf-8") as f:
            users = json.load(f)

        if username in users and users[username]["password"] == password:
            self.authenticated_user = {"username": username, "role": users[username]["role"]}
            self.accept()
        else:
            QMessageBox.critical(self, "认证异常", "安全凭证校验不通过，拒绝下发控制台令牌")

    def handle_register(self):
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        role = self.role_box.currentText()

        if self.strength_bar.value() < 75:
            QMessageBox.warning(self, "策略拒绝", "密码复杂度未达到企业级安全审计指标（需包含大写字母、数字及特殊符号）")
            return

        with open(self.db_file, "r", encoding="utf-8") as f:
            users = json.load(f)

        if username in users:
            QMessageBox.warning(self, "节点冲突", "该用户节点在集群中已存在")
            return

        users[username] = {"password": password, "role": role}
        with open(self.db_file, "w", encoding="utf-8") as f:
            json.dump(users, f, indent=4)

        QMessageBox.information(self, "同步成功", "安全凭证已成功落盘并同步至集群中")

    def get_authenticated_user(self):
        return self.authenticated_user