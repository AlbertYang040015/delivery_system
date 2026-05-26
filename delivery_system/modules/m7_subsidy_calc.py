import time
import math
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QComboBox, QHeaderView, QMessageBox,
                             QDoubleSpinBox, QProgressBar, QSpinBox)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor


class SubsidyCalculatorModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 动态定价与补贴核心算法参数内核 ====================
        self.base_delivery_fee = 5.0  # 基准基础运费 (元)
        self.platform_retain_rate = 0.20  # 平台常规留存佣金比例 (20%)

        # 实时供需快照 (用于驱动非线性对数定价模型)
        self.active_orders_count = 45  # 积压订单规模
        self.active_riders_count = 15  # 可调配运力规模
        self.current_weather_level = 1.0  # 天气恶劣系数等级 (1.0~3.0)

        # 仿真结算订单历史仓储池
        self.billing_records = [
            {"id": "BILL-001", "type": "快餐类", "base": 5.0, "demand_ratio": 2.5, "weather": 1.0, "time_bonus": 1.5},
            {"id": "BILL-002", "type": "大宗夜宵", "base": 8.0, "demand_ratio": 4.0, "weather": 2.2, "time_bonus": 3.0},
            {"id": "BILL-003", "type": "药急送", "base": 6.0, "demand_ratio": 1.2, "weather": 1.0, "time_bonus": 0.0},
            {"id": "BILL-004", "type": "海鲜烧烤", "base": 7.5, "demand_ratio": 3.5, "weather": 2.8, "time_bonus": 4.5},
            {"id": "BILL-005", "type": "下午茶饮", "base": 5.0, "demand_ratio": 0.8, "weather": 1.0, "time_bonus": 0.0}
        ]

        self.init_ui()
        self.execute_subsidy_pricing_pipeline()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：供需阻抗实时仿真操纵区 ====================
        top_group = QGroupBox("全网实时物理供需动态杠杆调节阀")
        top_layout = QHBoxLayout(top_group)

        top_layout.addWidget(QLabel("商圈积压订单数:"))
        self.sb_orders = QSpinBox()
        self.sb_orders.setRange(1, 300)
        self.sb_orders.setValue(45)
        self.sb_orders.valueChanged.connect(self.handler_demand_leverage_mutate)
        top_layout.addWidget(self.sb_orders)

        top_layout.addWidget(QLabel("商圈在线骑手员:"))
        self.sb_riders = QSpinBox()
        self.sb_riders.setRange(1, 150)
        self.sb_riders.setValue(15)
        self.sb_riders.valueChanged.connect(self.handler_demand_leverage_mutate)
        top_layout.addWidget(self.sb_riders)

        top_layout.addWidget(QLabel("天灾恶劣天气评级:"))
        self.combo_weather_level = QComboBox()
        self.combo_weather_level.addItem("☀️ 晴天常态 (无气象溢价)", 1.0)
        self.combo_weather_level.addItem("🌧️ 黄色暴雨警报 (中度加价)", 1.8)
        self.combo_weather_level.addItem("⛈️ 橙色红色台风破产态 (重度补贴)", 3.0)
        self.combo_weather_level.currentIndexChanged.connect(self.handler_demand_leverage_mutate)
        top_layout.addWidget(self.combo_weather_level)
        top_layout.addStretch()

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：计费主大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：全网实时双向账单对账大盘】
        left_box = QGroupBox("当前供需杠杆下的实时多维度账单分账大盘")
        left_vbox = QVBoxLayout(left_box)

        self.lbl_pricing_kpi = QLabel("正在核算全网精细化账单分账模型...")
        self.lbl_pricing_kpi.setStyleSheet(
            "background-color: #111827; padding: 12px; border-radius: 6px; font-weight: bold; font-family: 'Consolas'; font-size: 13px; color: #10B981; line-height: 22px;")
        left_vbox.addWidget(self.lbl_pricing_kpi)

        self.billing_table = QTableWidget()
        self.billing_table.setColumnCount(7)
        self.billing_table.setHorizontalHeaderLabels(
            ["账单编号", "订单属性", "基础运费", "供需溢价加收", "气象/高峰补贴", "用户最终实付", "骑手最终实得"])
        self.billing_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left_vbox.addWidget(self.billing_table)

        workspace_layout.addWidget(left_box, 7)

        # 【右翼：财务底线与抽佣杠杆调优面板】
        right_box = QGroupBox("平台财务中枢与抽佣参数调整")
        right_vbox = QVBoxLayout(right_box)

        config_group = QGroupBox("基础计费底线超参数微调")
        config_layout = QVBoxLayout(config_group)

        config_layout.addWidget(QLabel("全网基础基准运费 (元):"))
        self.spin_base_fee = QDoubleSpinBox()
        self.spin_base_fee.setRange(3.0, 15.0)
        self.spin_base_fee.setValue(5.0)
        self.spin_base_fee.setSingleStep(0.5)
        config_layout.addWidget(self.spin_base_fee)

        config_layout.addWidget(QLabel("平台留存常规抽佣比例 (%):"))
        self.spin_retain_rate = QDoubleSpinBox()
        self.spin_retain_rate.setRange(5.0, 35.0)
        self.spin_retain_rate.setValue(20.0)
        self.spin_retain_rate.setSingleStep(1.0)
        config_layout.addWidget(self.spin_retain_rate)

        right_vbox.addWidget(config_group)

        # 极限业务场景快速宏注入
        macro_group = QGroupBox("极端高压业务财务场景一键注入")
        macro_layout = QVBoxLayout(macro_group)

        self.btn_macro_normal = QPushButton("🟢 常态均衡宏 (运力充沛)")
        self.btn_macro_surge = QPushButton("🔥 午高峰暴雨宏 (供需崩溃)")
        self.btn_macro_night = QPushButton("🌙 夜间单荒宏 (无单空歇)")

        macro_layout.addWidget(self.btn_macro_normal)
        macro_layout.addWidget(self.btn_macro_surge)
        macro_layout.addWidget(self.btn_macro_night)
        right_vbox.addWidget(macro_group)

        self.btn_recalc_billing = QPushButton("🧮 强制全网实时清算账单")
        self.btn_recalc_billing.setStyleSheet(
            "background-color: #2563EB; color: white; font-weight: bold; padding: 12px;")
        right_vbox.addWidget(self.btn_recalc_billing)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 3)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路审计中心 ====================
        audit_group = QGroupBox("动态溢价与运力补贴核心审计追溯中心")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定全量按钮交互事件总线 ====================
        self.btn_recalc_billing.clicked.connect(self.action_trigger_manual_financial_recalc)
        self.btn_macro_normal.clicked.connect(lambda: self.inject_financial_scenario_macro(30, 40, 0))
        self.btn_macro_surge.clicked.connect(lambda: self.inject_financial_scenario_macro(180, 12, 2))
        self.btn_macro_night.clicked.connect(lambda: self.inject_financial_scenario_macro(5, 35, 0))

        self.push_audit_log("SYS", "动态溢价清算引擎（SurgePricing-Kernel）安全切入常态化侦听。")

    # ==================== 🔄 核心算法层：对数级供需非线性分账结算 ====================
    def handler_demand_leverage_mutate(self):
        self.active_orders_count = self.sb_orders.value()
        self.active_riders_count = self.sb_riders.value()

        w_data = self.combo_weather_level.currentData()
        self.current_weather_level = w_data if w_data is not None else 1.0

        self.execute_subsidy_pricing_pipeline()

    def inject_financial_scenario_macro(self, o_count, r_count, w_index):
        self.sb_orders.setValue(o_count)
        self.sb_riders.setValue(r_count)
        self.combo_weather_level.setCurrentIndex(w_index)
        self.push_audit_log("MACRO", f"财务宏指引：全网无条件切换至目标极限场景拓扑面。")

    def execute_subsidy_pricing_pipeline(self):
        """
        高能核心管线：应用供需阻抗对数算法模型，实时重塑全网双向账单
        """
        self.base_delivery_fee = self.spin_base_fee.value()
        self.platform_retain_rate = self.spin_retain_rate.value() / 100.0

        # 1. 💡【核心硬核非线性定价算法】：核算当前全局的实时供需溢价系数
        # 基础负载比 ratio = 订单数 / 骑手数
        load_ratio = self.active_orders_count / max(self.active_riders_count, 1)

        # 采用对数平滑曲线模拟溢价爆破：当单效比 > 1 时，每翻一倍，溢价呈对数递增
        if load_ratio > 1.0:
            surge_dynamic_fee = math.log(load_ratio + 1, 2) * 4.0 * self.current_weather_level
        else:
            surge_dynamic_fee = 0.0

        self.billing_table.setRowCount(len(self.billing_records))

        total_customer_paid = 0.0
        total_rider_earned = 0.0

        for idx, rec in enumerate(self.billing_records):
            # 2. 结合样本历史特征，混合当前供需参数进行订单颗粒度微调
            order_base = self.base_delivery_fee if rec["base"] == 5.0 else rec["base"]

            # 用户侧实付 = 基础运费 + 全局动态供需溢价
            customer_surge = surge_dynamic_fee * (rec["demand_ratio"] / 2.0)
            final_customer_pay = order_base + customer_surge

            # 3. 运力侧补贴 = 天灾天气层级专项补贴 + 时段高峰冲单津贴
            weather_subsidy = (self.current_weather_level - 1.0) * 6.0 * rec["weather"]
            time_bonus = rec["time_bonus"] if load_ratio > 2.0 else 0.0
            total_subsidy = weather_subsidy + time_bonus

            # 4. 💡【双向核心分账公式】：
            # 骑手实得 = (用户实付 * (1 - 平台抽佣比例)) + 平台100%全额倒灌的外部专项天灾补贴
            final_rider_earn = (final_customer_pay * (1.0 - self.platform_retain_rate)) + total_subsidy

            total_customer_paid += final_customer_pay
            total_rider_earned += final_rider_earn

            # 5. 渲染单条对账流水行
            self.billing_table.setItem(idx, 0, QTableWidgetItem(rec["id"]))
            self.billing_table.setItem(idx, 1, QTableWidgetItem(rec["type"]))
            self.billing_table.setItem(idx, 2, QTableWidgetItem(f"¥{order_base:.2f}"))
            self.billing_table.setItem(idx, 3, QTableWidgetItem(f"¥{customer_surge:.2f}"))
            self.billing_table.setItem(idx, 4, QTableWidgetItem(f"¥{total_subsidy:.2f}"))

            cust_item = QTableWidgetItem(f"¥{final_customer_pay:.2f}")
            cust_item.setForeground(QColor("#F59E0B") if customer_surge > 5.0 else QColor("#FFFFFF"))
            self.billing_table.setItem(idx, 5, cust_item)

            rider_item = QTableWidgetItem(f"¥{final_rider_earn:.2f}")
            rider_item.setForeground(QColor("#10B981") if total_subsidy > 0 else QColor("#3B82F6"))
            self.billing_table.setItem(idx, 6, rider_item)

        # 6. 计算平台总净剩余（留存佣金 - 倒灌天灾补贴），评估大盘财务健康度
        platform_net_profit = total_customer_paid - total_rider_earned

        kpi_text = (
            f"📊 实时大盘财务核算快照：\n"
            f"🔹 预测用户侧总计注入流水: ¥{total_customer_paid:.2f}  |  "
            f"🚴 预测放发运力端总计薪酬: ¥{total_rider_earned:.2f}\n"
            f"💰 平台大盘轧差单期净剩余: ¥{platform_net_profit:.2f} "
        )
        if platform_net_profit < 0:
            kpi_text += "🔴 警告：当前正处于「补贴倒贴抗天灾」亏损状态，平台全力输血保障物理网格运力不崩盘！"
            self.lbl_pricing_kpi.setStyleSheet(
                "background-color: #111827; padding: 12px; border-radius: 6px; font-weight: bold; font-family: 'Consolas'; font-size: 13px; color: #EF4444; line-height: 22px;")
        else:
            kpi_text += "🍏 状态：财务大盘循环健康，抽佣留存顺利截流。"
            self.lbl_pricing_kpi.setStyleSheet(
                "background-color: #111827; padding: 12px; border-radius: 6px; font-weight: bold; font-family: 'Consolas'; font-size: 13px; color: #10B981; line-height: 22px;")

        self.lbl_pricing_kpi.setText(kpi_text)

    def action_trigger_manual_financial_recalc(self):
        self.execute_subsidy_pricing_pipeline()
        self.push_audit_log("CLEANSE", "超管发起强制性全网财务审计对账流，大盘分账模型校准完成。")
        QMessageBox.information(self, "全网清算完毕",
                                "大盘动态溢价与专项补贴分账链条重新对齐！\n全网账单实时财务轧差完成。")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")


def get_widget(user_info):
    """
    对接统一热拔插大厅标准的开放接口契约规范
    """
    return SubsidyCalculatorModule(user_info)