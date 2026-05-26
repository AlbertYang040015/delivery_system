import sys
import importlib
from PyQt6.QtWidgets import QMainWindow, QWidget, QHBoxLayout, QVBoxLayout, QListWidget, QStackedWidget, QLabel, \
    QPushButton, QMessageBox
from PyQt6.QtCore import Qt
from ui.style_sheets import ThemeStyles


class MainWindow(QMainWindow):
    def __init__(self, session_mgr):
        super().__init__()
        self.session_mgr = session_mgr
        self.loaded_modules = {}

        self.menu_mapping = [
            ("订单动态指派", "m1_order_dispatch"),
            ("骑手路径优化", "m2_route_opt"),
            ("商圈围栏调度", "m3_geo_fence"),
            ("骑手状态流转", "m4_rider_status"),
            ("高峰期流量控制", "m5_rush_hour"),
            ("时效损失预测", "m6_eta_predict"),
            ("动态运费与补贴", "m7_subsidy_calc"),
            ("运力过载熔断", "m8_capacity_alert"),
            ("站点资源动态均衡", "m9_station_load"),
            ("历史轨迹一致性审计", "m10_history_track")
        ]
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("外卖平台路径配置系统 (内核版本 V2.0)")
        self.resize(1360, 768)
        self.setStyleSheet(ThemeStyles.DARK_CONSOLE_QSS)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QHBoxLayout(central_widget)

        sidebar = QWidget()
        sidebar.setFixedWidth(260)
        sidebar_layout = QVBoxLayout(sidebar)

        self.user_info_card = QLabel(
            f"操作员: {self.session_mgr.active_user['username']}\n权限组: {self.session_mgr.active_user['role']}"
        )
        self.user_info_card.setStyleSheet(
            "color: #3B82F6; padding: 10px; background: #111827; border-radius: 6px; font-weight: bold; line-height: 18px;")
        sidebar_layout.addWidget(self.user_info_card)

        self.navigator_list = QListWidget()
        for label, _ in self.menu_mapping:
            self.navigator_list.addItem(label)
        sidebar_layout.addWidget(self.navigator_list)

        self.hot_reload_btn = QPushButton("注入热更新业务逻辑")
        self.hot_reload_btn.setStyleSheet(
            "background-color: #10B981; color: white; padding: 12px; border-radius: 6px; font-weight: bold; font-size: 13px;")
        self.hot_reload_btn.clicked.connect(self.trigger_hot_reload)
        sidebar_layout.addWidget(self.hot_reload_btn)

        self.work_stage = QStackedWidget()

        layout.addWidget(sidebar)
        layout.addWidget(self.work_stage)

        self.navigator_list.currentRowChanged.connect(self.route_navigation_workflow)
        self.navigator_list.setCurrentRow(0)

    def route_navigation_workflow(self, index):
        if index < 0 or index >= len(self.menu_mapping):
            return
        label, mod_key = self.menu_mapping[index]

        if not self.session_mgr.evaluate_access(mod_key):
            denied_widget = QWidget()
            d_layout = QVBoxLayout(denied_widget)
            err_lbl = QLabel(
                f"⚠️ 安全红线阻断：由于安全策略，当前权限组 [{self.session_mgr.active_user['role']}] 拒绝访问《{label}》模块")
            err_lbl.setStyleSheet("color: #EF4444; font-size: 15px; font-weight: bold;")
            err_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            d_layout.addWidget(err_lbl)

            self.clear_stage_at_index(index)
            self.work_stage.insertWidget(index, denied_widget)
            self.work_stage.setCurrentIndex(index)
            return

        try:
            full_path = f"modules.{mod_key}"
            if full_path in sys.modules:
                importlib.reload(sys.modules[full_path])
            target_module = importlib.import_module(full_path)

            if hasattr(target_module, "get_widget"):
                view_widget = target_module.get_widget(self.session_mgr.active_user)
                self.clear_stage_at_index(index)
                self.work_stage.insertWidget(index, view_widget)
                self.work_stage.setCurrentIndex(index)
        except Exception as e:
            err_widget = QLabel(
                f"模块未就绪或加载崩溃:\n{str(e)}\n\n(提示：若该菜单对应的业务文件目前仍为空白，此属正常挂载现象，请等待编写)")
            err_widget.setStyleSheet("color: #F59E0B; padding: 40px; font-size: 14px;")
            err_widget.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.clear_stage_at_index(index)
            self.work_stage.insertWidget(index, err_widget)
            self.work_stage.setCurrentIndex(index)

    def clear_stage_at_index(self, index):
        current = self.work_stage.widget(index)
        if current:
            self.work_stage.removeWidget(current)
            current.deleteLater()

    def trigger_hot_reload(self):
        idx = self.navigator_list.currentRow()
        if idx >= 0:
            self.route_navigation_workflow(idx)
            QMessageBox.information(self, "热拔插就绪", "底层业务规则引擎流水线已完成无缝热更新。")