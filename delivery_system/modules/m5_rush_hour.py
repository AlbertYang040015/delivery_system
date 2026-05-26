import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QHeaderView, QMessageBox, QSlider,
                             QProgressBar, QFrame, QDial)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor


class RushHourRateLimiterModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 漏斗限流算法核心参数内核 ====================
        self.bucket_capacity = 100  # 漏斗最大容积限制（缓冲队列上限）
        self.water_level = 0.0  # 当前漏斗内的积压订单量（当前水位）
        self.leak_rate = 12.0  # 漏斗核心流出速率 (每秒能处理核销的订单数)

        self.last_leak_time = time.time()  # 上次算法结算时戳

        # 统计看板计数器
        self.total_incoming_orders = 0
        self.total_processed_orders = 0
        self.total_dropped_orders = 0

        # 运行状态锁
        self.is_global_melted = False  # 全网强行熔断阻断闸

        # 内存缓冲虚拟订单流水链
        self.buffer_queue_snapshot = []

        self.init_ui()
        self.activate_asynchronous_traffic_and_leak_engine()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：漏斗算法核心 KPI 数字化看板 ====================
        kpi_group = QGroupBox("全网高峰突发流量限流监控大盘")
        kpi_layout = QHBoxLayout(kpi_group)

        self.lbl_kpi_incoming = QLabel("总涌入请求: 0 单")
        self.lbl_kpi_processed = QLabel("安全指派处理: 0 单")
        self.lbl_kpi_dropped = QLabel("阻断拦截降级: 0 单")

        for lbl in [self.lbl_kpi_incoming, self.lbl_kpi_processed, self.lbl_kpi_dropped]:
            lbl.setStyleSheet(
                "font-size: 15px; font-weight: bold; font-family: 'Consolas'; color: #F59E0B; background-color: #111827; padding: 10px; border-radius: 4px;")
            kpi_layout.addWidget(lbl)

        self.lbl_kpi_dropped.setStyleSheet(
            "font-size: 15px; font-weight: bold; font-family: 'Consolas'; color: #EF4444; background-color: #111827; padding: 10px; border-radius: 4px;")
        global_layout.addWidget(kpi_group, 1)

        # ==================== 2. 中部：流进流出仿真主战大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：漏斗动态水位计与排队镜像视图】
        left_box = QGroupBox("自适应漏斗算法核心水位缓冲队列区")
        left_vbox = QVBoxLayout(left_box)

        # 水位图形化进度条呈现
        water_frame = QHBoxLayout()
        water_frame.addWidget(QLabel("漏斗核心当前积压水位:"))
        self.bucket_progress = QProgressBar()
        self.bucket_progress.setRange(0, 100)
        self.bucket_progress.setValue(0)
        self.bucket_progress.setTextVisible(True)
        self.bucket_progress.setFixedHeight(22)
        self.bucket_progress.setStyleSheet(
            "QProgressBar { text-align: center; font-weight: bold; } QProgressBar::chunk { background-color: #3B82F6; }")
        water_frame.addWidget(self.bucket_progress)
        left_vbox.addLayout(water_frame)

        # 缓冲区快照表格
        self.queue_table = QTableWidget()
        self.queue_table.setColumnCount(4)
        self.queue_table.setHorizontalHeaderLabels(["排队序列", "高并发订单流水", "当前阻抗耗时估算", "流控调度策略"])
        self.queue_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left_vbox.addWidget(self.queue_table)

        main_actions = QHBoxLayout()
        self.btn_burst_traffic = QPushButton("🔥 模拟瞬间爆发大宗突发订单群 (高压测试)")
        self.btn_burst_traffic.setStyleSheet(
            "background-color: #EA580C; color: white; font-weight: bold; padding: 8px;")
        main_actions.addWidget(self.btn_burst_traffic)
        left_vbox.addLayout(main_actions)

        workspace_layout.addWidget(left_box, 6)

        # 【右翼：控流操纵杆与阻抗系数调优面板】
        right_box = QGroupBox("分布式降级削峰阻抗决策面板")
        right_vbox = QVBoxLayout(right_box)

        # 阻抗调节旋钮器
        dial_group = QGroupBox("内核每秒最大核销流出率 (Leak Rate)")
        dial_layout = QVBoxLayout(dial_group)
        self.rate_dial = QDial()
        self.rate_dial.setRange(2, 50)
        self.rate_dial.setValue(12)
        self.rate_dial.setNotchesVisible(True)
        self.lbl_dial_val = QLabel("核心流出速率: 12 单/秒")
        self.lbl_dial_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_dial_val.setStyleSheet("font-weight: bold; color: #10B981;")
        dial_layout.addWidget(self.rate_dial)
        dial_layout.addWidget(self.lbl_dial_val)
        right_vbox.addWidget(dial_group)

        # 容量滑块
        slider_group = QGroupBox("动态调整漏斗最大缓冲容积限制 (Capacity)")
        slider_layout = QVBoxLayout(slider_group)
        self.capacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.capacity_slider.setRange(20, 200)
        self.capacity_slider.setValue(100)
        self.lbl_slider_val = QLabel("最大缓冲队列上限: 100 单")
        slider_layout.addWidget(self.capacity_slider)
        slider_layout.addWidget(self.lbl_slider_val)
        right_vbox.addWidget(slider_group)

        # 终极一键熔断阻断器
        melt_group = QGroupBox("极端天灾应急安全红线中枢")
        melt_layout = QVBoxLayout(melt_group)
        self.btn_toggle_melt = QPushButton("🚨 启动全网紧急限流熔断阻断闸")
        self.btn_toggle_melt.setStyleSheet(
            "background-color: #DC2626; color: white; font-weight: bold; padding: 14px; font-size: 13px;")
        melt_layout.addWidget(self.btn_toggle_melt)
        right_vbox.addWidget(melt_group)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 4)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路削峰限流审计中心 ====================
        audit_group = QGroupBox("自适应削峰控流引擎（RateLimiter-Kernel）高频流式审计中心")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        self.audit_logger.setFontPointSize(10)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定底层控制链交互总线 ====================
        self.rate_dial.valueChanged.connect(self.handler_dial_rate_recalibration)
        self.capacity_slider.valueChanged.connect(self.handler_slider_capacity_recalibration)
        self.btn_burst_traffic.clicked.connect(self.action_trigger_manual_high_pressure_burst)
        self.btn_toggle_melt.clicked.connect(self.action_toggle_global_melt_switch)

        self.push_audit_log("SYS", "自适应高并发限流漏斗内核装载就绪，算法防火墙切入实时侦听。")

    # ==================== 🔄 异步高频流量流逝与泄露算法引擎 ====================
    def activate_asynchronous_traffic_and_leak_engine(self):
        self.traffic_timer = QTimer(self)
        self.traffic_timer.timeout.connect(self.kernel_rate_limiter_high_frequency_loop)
        self.traffic_timer.start(100)  # 0.1秒级物理大盘轮询

    def kernel_rate_limiter_high_frequency_loop(self):
        current_now = time.time()
        time_delta = current_now - self.last_leak_time
        self.last_leak_time = current_now

        # 💡【漏斗算法核心】：依据时间差，计算漏斗应该处理完毕的订单配额
        leaked_amount = time_delta * self.leak_rate

        if self.water_level > 0:
            self.water_level = max(0.0, self.water_level - leaked_amount)
            processed_count = int(leaked_amount) if leaked_amount >= 1 else 1
            if len(self.buffer_queue_snapshot) > 0:
                actual_pop = min(processed_count, len(self.buffer_queue_snapshot))
                for _ in range(actual_pop):
                    if self.buffer_queue_snapshot:
                        self.buffer_queue_snapshot.pop(0)
                self.total_processed_orders += actual_pop

        # 常态化随机突发高峰模拟（每0.1秒有35%概率涌入突发小波流订单）
        if not self.is_global_melted and random.random() < 0.35:
            simulated_incoming = random.randint(1, 8)
            self.total_incoming_orders += simulated_incoming

            for _ in range(simulated_incoming):
                if self.water_level < self.bucket_capacity:
                    self.water_level += 1.0
                    order_id = f"REQ-{random.randint(10000, 99999)}"
                    self.buffer_queue_snapshot.append(order_id)
                else:
                    self.total_dropped_orders += 1
                    if random.random() < 0.05:  # 降低抽样频率，防止文本框内存溢出
                        self.push_audit_log("LIMITER", "⚠️ 警告：系统水位超出物理硬上限！触发降级拒绝机制！")

        self.view_render_limiter_state_board()

    # ==================== 🛠️ 控流操纵杆控制流微调线 ====================
    def handler_dial_rate_recalibration(self):
        self.leak_rate = float(self.rate_dial.value())
        self.lbl_dial_val.setText(f"核心流出速率: {self.leak_rate:.1f} 单/秒")
        self.push_audit_log("ALGO", f"算法内核重构：超管动态疏通管道，核销速率校准为 {self.leak_rate} 单/秒")

    def handler_slider_capacity_recalibration(self):
        self.bucket_capacity = self.capacity_slider.value()
        self.lbl_slider_val.setText(f"最大缓冲队列上限: {self.bucket_capacity} 单")
        self.push_audit_log("ALGO", f"算法内核重构：缓冲队列水闸容积物理变更 ➔ {self.bucket_capacity} 单元")

    def action_trigger_manual_high_pressure_burst(self):
        if self.is_global_melted:
            return

        burst_count = 45
        self.total_incoming_orders += burst_count

        accepted_burst = 0
        dropped_burst = 0

        for _ in range(burst_count):
            if self.water_level < self.bucket_capacity:
                self.water_level += 1.0
                order_id = f"BURST-{random.randint(1000, 9999)}"
                self.buffer_queue_snapshot.append(order_id)
                accepted_burst += 1
            else:
                self.total_dropped_orders += 1
                dropped_burst += 1

        self.push_audit_log("STRESS_TEST", f"🔥 突发瞬时强压注入！订单规模: {burst_count} 笔 | 缓冲吸纳: {accepted_burst} 笔 | 瞬时削峰溢出剔除: {dropped_burst} 笔")
        self.view_render_limiter_state_board()

    def action_toggle_global_melt_switch(self):
        self.is_global_melted = not self.is_global_melted
        if self.is_global_melted:
            self.btn_toggle_melt.setText("🟢 强效释放：解冻并回复全网控流阀")
            self.btn_toggle_melt.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 14px;")
            self.push_audit_log("MELT", "🚨 终极核熔断阻断：触发全网物理隔离熔断！全速出清残余队列水位！")
        else:
            self.btn_toggle_melt.setText("🚨 启动全网紧急限流熔断阻断闸")
            self.btn_toggle_melt.setStyleSheet("background-color: #DC2626; color: white; font-weight: bold; padding: 14px;")
            self.push_audit_log("MELT", "🟢 熔断解除：全网接入拓扑网闸复位，重新接收业务倒灌。")

    # ==================== 🗄️ 大盘渲染与视图联动控制层 ====================
    def view_render_limiter_state_board(self):
        self.lbl_kpi_incoming.setText(f"总涌入请求: {self.total_incoming_orders} 单")
        self.lbl_kpi_processed.setText(f"安全指派处理: {self.total_processed_orders} 单")
        self.lbl_kpi_dropped.setText(f"阻断拦截降级: {self.total_dropped_orders} 单")

        pct = int((self.water_level / self.bucket_capacity) * 100)
        pct = min(max(pct, 0), 100)
        self.bucket_progress.setValue(pct)
        self.bucket_progress.setFormat(f"当前排队积压水位: {int(self.water_level)}单 / 容量极限 {self.bucket_capacity}单 ({pct}%)")

        if self.is_global_melted:
            self.bucket_progress.setStyleSheet("QProgressBar::chunk { background-color: #7C3AED; }")
        elif pct > 85:
            self.bucket_progress.setStyleSheet("QProgressBar::chunk { background-color: #DC2626; }")
        elif pct > 50:
            self.bucket_progress.setStyleSheet("QProgressBar::chunk { background-color: #EA580C; }")
        else:
            self.bucket_progress.setStyleSheet("QProgressBar::chunk { background-color: #10B981; }")

        display_scale = min(8, len(self.buffer_queue_snapshot))
        self.queue_table.setRowCount(display_scale)

        for idx in range(display_scale):
            req_id = self.buffer_queue_snapshot[idx]
            self.queue_table.setItem(idx, 0, QTableWidgetItem(f"队首第 [ {idx + 1} ] 顺位"))
            self.queue_table.setItem(idx, 1, QTableWidgetItem(req_id))

            eta_delay = (idx + 1) / self.leak_rate
            self.queue_table.setItem(idx, 2, QTableWidgetItem(f"预计排队等待 {eta_delay:.2f} 秒"))

            strategy_item = QTableWidgetItem("⏳ 削峰缓冲排队中")
            strategy_item.setForeground(QColor("#3B82F6"))
            if display_scale > 5 and idx < 2:
                strategy_item.setText("⚡ 优先引导出流")
                strategy_item.setForeground(QColor("#10B981"))
            self.queue_table.setItem(idx, 3, strategy_item)

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        if hasattr(self, 'audit_logger') and self.audit_logger is not None:
            self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")

    # ==================== 🛠️ 工业级对齐主控大厅的自动化轮询规范 ====================
    def execute_automated_optimization_matrix(self):
        """
        🚀 完美履行契约：大厅在后台切走本菜单时，高频轮询本方法维持漏斗运转
        """
        self.kernel_rate_limiter_high_frequency_loop()
        return True


# ==================== 🚀 完美合规的动态热插拔大厅反射契约接口 ====================
def get_widget(user_info):
    """
    统一分布式大厅热更新调用标准契约接口（已完美修补结束符号与返回链）
    """
    return RushHourRateLimiterModule(user_info)