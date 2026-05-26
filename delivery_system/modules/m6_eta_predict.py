import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QComboBox, QHeaderView, QMessageBox,
                             QDoubleSpinBox, QProgressBar)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

# 跨包引入底层空间几何摩擦力引擎
from core_engine.geo_calc import GeoCalculator


class ETAPredictionModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 ETA 机器学习多因子回归权重内核 ====================
        self.weight_merchant = 1.2  # 商家出餐阻抗系数
        self.weight_travel = 1.5  # 道路行驶空间摩擦系数 (单位距离耗时)
        self.weight_delivery = 2.0  # 最后一公里爬楼阻抗系数

        # 实时环境宏观修正因子
        self.weather_coefficient = 1.0  # 天气系数 (晴天1.0, 暴雨1.5)
        self.period_coefficient = 1.0  # 时段系数 (常态1.0, 峰值1.3)

        # 仿真订单样本仓储池
        self.eta_order_samples = [
            {"id": "ORD-ETA-01", "merchant": "正餐类 (需重度烹饪)", "dist_points": ((10, 10), (25, 30)), "floors": 18,
             "real_time": 42.5},
            {"id": "ORD-ETA-02", "merchant": "茶饮类 (高频流水线)", "dist_points": ((5, 15), (12, 18)), "floors": 1,
             "real_time": 18.2},
            {"id": "ORD-ETA-03", "merchant": "快餐类 (常态预制件)", "dist_points": ((40, 42), (55, 65)), "floors": 6,
             "real_time": 29.8},
            {"id": "ORD-ETA-04", "merchant": "烧烤类 (夜间高阻抗)", "dist_points": ((20, 55), (45, 75)), "floors": 24,
             "real_time": 55.0},
            {"id": "ORD-ETA-05", "merchant": "轻食类 (即配即走)", "dist_points": ((30, 25), (32, 28)), "floors": 3,
             "real_time": 15.4}
        ]

        self.init_ui()
        self.execute_eta_regression_pipeline()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：宏观天气时段控制矩阵 ====================
        top_group = QGroupBox("实时外部宏观物理摩擦系数修正中枢")
        top_layout = QHBoxLayout(top_group)

        top_layout.addWidget(QLabel("当前外部天气变迁状态:"))
        self.combo_weather = QComboBox()
        self.combo_weather.addItem("☀️ 晴空万里 (阻抗基准 1.0x)", 1.0)
        self.combo_weather.addItem("🌧️ 暴雨倾盆 (航路摩擦 1.4x)", 1.4)
        self.combo_weather.addItem("❄️ 极寒大雪 (运力减速 1.7x)", 1.7)
        self.combo_weather.setFixedWidth(220)
        self.combo_weather.currentIndexChanged.connect(self.handler_environmental_factor_mutate)
        top_layout.addWidget(self.combo_weather)

        top_layout.addWidget(QLabel("当前时间段激变控制:"))
        self.combo_period = QComboBox()
        self.combo_period.addItem("☕ 闲时非高峰 (时段权重 1.0x)", 1.0)
        self.combo_period.addItem("🍔 核心午间高峰 (出餐拥堵 1.3x)", 1.3)
        self.combo_period.addItem("🌙 深夜恶劣档口 (爆单积压 1.5x)", 1.5)
        self.combo_period.setFixedWidth(220)
        self.combo_period.currentIndexChanged.connect(self.handler_environmental_factor_mutate)
        top_layout.addWidget(self.combo_period)
        top_layout.addStretch()

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：ETA 测算主大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：全样本多因子时间解构看板】
        left_box = QGroupBox("全网积压订单三因子时效回归解构模型看板")
        left_vbox = QVBoxLayout(left_box)

        self.eta_table = QTableWidget()
        self.eta_table.setColumnCount(7)
        self.eta_table.setHorizontalHeaderLabels(
            ["流水编号", "商户品类属性", "空间阻抗(公里)", "物理交付楼层", "基准ETA预测", "环境修正ETA",
             "历史真实耗时"])
        self.eta_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left_vbox.addWidget(self.eta_table)

        workspace_layout.addWidget(left_box, 7)

        # 【右翼：机器学习特征权重微调与拟合面板】
        right_box = QGroupBox("机器学习特征权重微调与拟合面板")
        right_vbox = QVBoxLayout(right_box)

        # 权重微调器群
        param_group = QGroupBox("特征阻抗回归权重(Weight)离散校准")
        param_layout = QVBoxLayout(param_group)

        param_layout.addWidget(QLabel("出餐阻抗 (Merchant Delay):"))
        self.spin_w_merchant = QDoubleSpinBox()
        self.spin_w_merchant.setRange(0.5, 4.0)
        self.spin_w_merchant.setSingleStep(0.1)
        self.spin_w_merchant.setValue(1.2)
        param_layout.addWidget(self.spin_w_merchant)

        param_layout.addWidget(QLabel("空间行驶阻抗 (Travel Delay):"))
        self.spin_w_travel = QDoubleSpinBox()
        self.spin_w_travel.setRange(0.5, 4.0)
        self.spin_w_travel.setSingleStep(0.1)
        self.spin_w_travel.setValue(1.5)
        param_layout.addWidget(self.spin_w_travel)

        param_layout.addWidget(QLabel("物理交付阻抗 (Floor Climb):"))
        self.spin_w_delivery = QDoubleSpinBox()
        self.spin_w_delivery.setRange(0.5, 5.0)
        self.spin_w_delivery.setSingleStep(0.1)
        self.spin_w_delivery.setValue(2.0)
        param_layout.addWidget(self.spin_w_delivery)

        right_vbox.addWidget(param_group)

        # 回归模型拟合度看板
        fit_group = QGroupBox("回归预测偏差拟合水平 (MSE)")
        fit_layout = QVBoxLayout(fit_group)
        self.lbl_mse_value = QLabel("均方误差 (MSE): 0.00")
        self.lbl_mse_value.setStyleSheet("font-size: 20px; font-weight: bold; color: #10B981; text-align: center;")
        self.lbl_mse_value.setAlignment(Qt.AlignmentFlag.AlignCenter)
        fit_layout.addWidget(self.lbl_mse_value)
        right_vbox.addWidget(fit_group)

        self.btn_relearn = QPushButton("🔄 一键重新拟合特征矩阵")
        self.btn_relearn.setStyleSheet("background-color: #2563EB; color: white; font-weight: bold; padding: 12px;")
        right_vbox.addWidget(self.btn_relearn)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 3)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路审计中心 ====================
        audit_group = QGroupBox("ETA智能预测核心引擎流式审计日志")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定全量按钮交互事件总线 ====================
        self.btn_relearn.clicked.connect(self.action_trigger_model_reweighting)

        self.push_audit_log("SYS", "ETA 机器学习回归解构引擎装载完毕。时效预测防线就绪。")

    # ==================== 🔄 核心算法层：多因子非线性回归结算 ====================
    def handler_environmental_factor_mutate(self):
        self.weather_coefficient = self.combo_weather.currentData()
        self.weather_coefficient = self.weather_coefficient if self.weather_coefficient is not None else 1.0
        self.period_coefficient = self.combo_period.currentData()
        self.period_coefficient = self.period_coefficient if self.period_coefficient is not None else 1.0

        self.execute_eta_regression_pipeline()
        self.push_audit_log("ENV_CHANGE",
                            f"宏观系数激变：天气系数调校为 {self.weather_coefficient}x，时段系数调校为 {self.period_coefficient}x")

    def execute_eta_regression_pipeline(self):
        """
        高能核心管线：跨包调用第一阶段的曼哈顿算法计算真实空间跨度，并代入回归方程结算双向 ETA
        """
        self.eta_table.setRowCount(len(self.eta_order_samples))

        total_squared_error = 0.0

        for idx, order in enumerate(self.eta_order_samples):
            # 1. 提取物理基础元数据，跨包调用第一阶段核心空间摩擦几何引擎
            p1, p2 = order["dist_points"]
            manhattan_dist = GeoCalculator.compute_manhattan_distance(p1, p2)

            # 2. 模拟商家出餐基准耗时（不同品类固化基础分值）
            base_merchant_cost = 15.0 if "需重度烹饪" in order["merchant"] else (
                8.0 if "高频流水线" in order["merchant"] else 12.0)

            # 3. 💡【核心硬核三因子回归算法】：计算基础基准预测时长值
            # ETA_Base = (出餐基准 * 商家权重) + (曼哈顿空间跨度 * 行驶权重) + (楼层 * 爬楼权重)
            base_eta = (base_merchant_cost * self.weight_merchant) + \
                       (manhattan_dist * self.weight_travel) + \
                       (order["floors"] * self.weight_delivery)

            # 4. 注入外部宏观天灾与高峰环境拥堵动态修正线
            adjusted_eta = base_eta * self.weather_coefficient * self.period_coefficient

            # 5. 累计计算当前的方差水平，用于拟合判定
            error_delta = adjusted_eta - order["real_time"]
            total_squared_error += (error_delta ** 2)

            # 6. 将解构数据灌注渲染回控制台表格
            self.eta_table.setItem(idx, 0, QTableWidgetItem(order["id"]))
            self.eta_table.setItem(idx, 1, QTableWidgetItem(order["merchant"]))
            self.eta_table.setItem(idx, 2, QTableWidgetItem(f"{manhattan_dist:.1f} km"))
            self.eta_table.setItem(idx, 3, QTableWidgetItem(f"{order['floors']} 层"))
            self.eta_table.setItem(idx, 4, QTableWidgetItem(f"{base_eta:.1f} 分钟"))

            adj_item = QTableWidgetItem(f"{adjusted_eta:.1f} 分钟")
            if adjusted_eta > 45.0:
                adj_item.setForeground(QColor("#EF4444"))  # 极高延时红色警告
            else:
                adj_item.setForeground(QColor("#3B82F6"))
            self.eta_table.setItem(idx, 5, adj_item)

            self.eta_table.setItem(idx, 6, QTableWidgetItem(f"{order['real_time']:.1f} 分钟"))

        # 计算并渲染均方误差（MSE）拟合度指标
        mse = total_squared_error / len(self.eta_order_samples)
        self.lbl_mse_value.setText(f"MSE 偏差值: {mse:.2f}")

        # 动态调优色彩反馈
        if mse < 15.0:
            self.lbl_mse_value.setStyleSheet(
                "font-size: 20px; font-weight: bold; color: #10B981; background-color: #111827; padding: 5px;")  # 拟合优秀绿色
        elif mse < 50.0:
            self.lbl_mse_value.setStyleSheet(
                "font-size: 20px; font-weight: bold; color: #F59E0B; background-color: #111827; padding: 5px;")  # 拟合一般橙色
        else:
            self.lbl_mse_value.setStyleSheet(
                "font-size: 20px; font-weight: bold; color: #EF4444; background-color: #111827; padding: 5px;")  # 拟合脱轨红色

    def action_trigger_model_reweighting(self):
        """
        超管一键模型重新训练拟合，将特征滑块的数值同步进算法内核，进行参数重构
        """
        self.weight_merchant = self.spin_w_merchant.value()
        self.weight_travel = self.spin_w_travel.value()
        self.weight_delivery = self.spin_w_delivery.value()

        self.execute_eta_regression_pipeline()
        self.push_audit_log("FITTER", f"机器学习参数重构！特征阵列刷新完毕，多因子空间已重新收敛。")
        QMessageBox.information(self, "拟合校准完毕",
                                "多因子时效回归模型超参数更新完成！\n系统已实时重塑全网 ETA 履约时间预测线。")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")


def get_widget(user_info):
    """
    统一热拔插大厅标准的开放接口契约
    """
    return ETAPredictionModule(user_info)