import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QHeaderView, QMessageBox, QProgressBar)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor


class StationLoadMonitorModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 核心站点物理负荷监控动态缓存池 ====================
        self.hub_stations_pool = {
            "HUB-01": {"name": "陆家嘴智能聚合中转站", "capacity": 500, "current_packages": 120, "inbound_riders": 8,
                       "throughput_rate": 85.0, "status": "HEALTHY"},
            "HUB-02": {"name": "徐家汇前置接驳核心仓", "capacity": 800, "current_packages": 740, "inbound_riders": 45,
                       "throughput_rate": 40.0, "status": "HEAVY"},
            "HUB-03": {"name": "张江高科骑手补给主站", "capacity": 400, "current_packages": 80, "inbound_riders": 3,
                       "throughput_rate": 95.0, "status": "HEALTHY"},
            "HUB-04": {"name": "五角场无人机配送枢纽", "capacity": 600, "current_packages": 580, "inbound_riders": 38,
                       "throughput_rate": 30.0, "status": "CRITICAL"},
            "HUB-05": {"name": "虹桥枢纽地下接驳冷链站", "capacity": 1000, "current_packages": 210,
                       "inbound_riders": 12, "throughput_rate": 90.0, "status": "HEALTHY"}
        }

        self.active_hub_id = "HUB-01"

        self.init_ui()
        self.recalculate_station_gravity_load()
        self.activate_asynchronous_load_balancer_engine()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：焦点审查站点状态锚点 ====================
        top_group = QGroupBox("当前选中的配送枢纽站点物理参数审查锚点")
        top_layout = QHBoxLayout(top_group)

        self.lbl_focus_hub = QLabel("聚焦站点：HUB-01 | 陆家嘴智能聚合中转站")
        self.lbl_focus_hub.setStyleSheet("font-size: 14px; font-weight: bold; color: #10B981;")
        top_layout.addWidget(self.lbl_focus_hub)
        top_layout.addStretch()

        self.lbl_system_balance_status = QLabel("大盘重力均衡状态：系统拓扑结构处于稳态")
        self.lbl_system_balance_status.setStyleSheet("font-weight: bold; color: #10B981; font-size: 13px;")
        top_layout.addWidget(self.lbl_system_balance_status)

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：站点负载及均衡仿真主大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：分布式中转站点负荷总览大盘】
        left_box = QGroupBox("全网核心微型前置仓与中转枢纽负荷监控大盘")
        left_vbox = QVBoxLayout(left_box)

        self.station_table = QTableWidget()
        self.station_table.setColumnCount(7)
        self.station_table.setHorizontalHeaderLabels(
            ["站点ID", "配送站点名称", "设计物理容积", "包裹积压堆积", "在站接驳骑手", "出站周转时效", "负荷均衡状态"])
        self.station_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.station_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.station_table.itemClicked.connect(self.event_table_row_focus_sync)
        left_vbox.addWidget(self.station_table)

        workspace_layout.addWidget(left_box, 7)

        # 【右翼：压力倒灌注入与流控均衡分流操纵杆】
        right_box = QGroupBox("集中式负载流控调度面板")
        right_vbox = QVBoxLayout(right_box)

        # 瞬时爆配压力注入
        stress_group = QGroupBox("大宗接驳件/骑手进站突发流入")
        stress_layout = QVBoxLayout(stress_group)
        self.btn_inject_packages = QPushButton("📦 爆仓测试：瞬间涌入 120 件接驳快件")
        self.btn_inject_packages.setStyleSheet("background-color: #EA580C; color: white; font-weight: bold;")
        self.btn_inject_riders = QPushButton("🚴 聚合强压：强制 15 名骑手进站接驳")
        self.btn_inject_riders.setStyleSheet("background-color: #7C3AED; color: white;")
        stress_layout.addWidget(self.btn_inject_packages)
        stress_layout.addWidget(self.btn_inject_riders)
        right_vbox.addWidget(stress_group)

        # 分流重力均衡防御中枢
        balance_group = QGroupBox("分布式重力均衡分流决策")
        balance_layout = QVBoxLayout(balance_group)
        self.btn_trigger_balance = QPushButton("⚡ 一键强制启动全网动态分流路由")
        self.btn_trigger_balance.setStyleSheet(
            "background-color: #2563EB; color: white; font-weight: bold; padding: 12px; font-size: 13px;")
        self.btn_clear_station = QPushButton("🧹 绿色通航：执行紧急清仓出战作业")
        self.btn_clear_station.setStyleSheet("background-color: #059669; color: white;")
        balance_layout.addWidget(self.btn_trigger_balance)
        balance_layout.addWidget(self.btn_clear_station)
        right_vbox.addWidget(balance_group)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 3)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路负载审计中心 ====================
        audit_group = QGroupBox("重力均衡流控引擎（HubBalancer-Kernel）流式审计流水线")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定全量按钮交互事件总线 ====================
        self.btn_inject_packages.clicked.connect(self.action_trigger_station_package_stress)
        self.btn_inject_riders.clicked.connect(self.action_trigger_station_rider_stress)
        self.btn_trigger_balance.clicked.connect(self.action_trigger_active_load_balancing_routing)
        self.btn_clear_station.clicked.connect(self.action_admin_clear_station_backlog)

        self.push_audit_log("SYS", "集中式核心站点负荷监控与重力均衡内核已切入常态化高频侦听。")

    # ==================== 🔄 异步高频物理吞吐消纳仿真时钟 ====================
    def activate_asynchronous_load_balancer_engine(self):
        """
        开启周期为 2.5 秒的异步仿真时钟，动态模拟站点的货件周转核销和日常吞吐过程
        """
        self.hub_timer = QTimer(self)
        self.hub_timer.timeout.connect(self.kernel_station_asynchronous_simulation_loop)
        self.hub_timer.start(2500)

    def kernel_station_asynchronous_simulation_loop(self):
        # 模拟站点无时无刻不在进行货件装车出站、出库和骑手离站消纳
        for hid, hub in self.hub_stations_pool.items():
            if hub["status"] == "BALANCED_DIVERTED":
                # 已启动分流机制：进件骤降，消纳全开
                hub["current_packages"] = max(10, hub["current_packages"] - random.randint(25, 45))
                hub["inbound_riders"] = max(2, hub["inbound_riders"] - random.randint(3, 6))
            else:
                # 常态自然流转波动
                hub["current_packages"] = max(20, hub["current_packages"] + random.randint(-15, 20))
                # 动态维持在合理容量范围内
                hub["current_packages"] = min(hub["capacity"] + 20, hub["current_packages"])
                hub["inbound_riders"] = max(1, hub["inbound_riders"] + random.randint(-2, 3))

        self.recalculate_station_gravity_load()

    # ==================== 🧠 核心算法层：站点重力负荷指数模型清算 ====================
    def recalculate_station_gravity_load(self):
        """
        硬核容量算法：站点重力负荷指数模型（Gravity Load Scoring）。
        Score = (当前包裹 / 总设计容积) * 50% + (在站骑手 / 进站物理警戒线 30人) * 30% + ((100 - 出站周转率) / 100) * 20%
        """
        self.station_table.setRowCount(len(self.hub_stations_pool))
        critical_hubs_count = 0

        for idx, (hid, hub) in enumerate(self.hub_stations_pool.items()):
            # 运行多指标多因子加权公式
            package_ratio = hub["current_packages"] / max(hub["capacity"], 1)
            rider_ratio = min(1.0, hub["inbound_riders"] / 30.0)
            turnover_loss_ratio = (100.0 - hub["throughput_rate"]) / 100.0

            gravity_load_score = (package_ratio * 0.5 + rider_ratio * 0.3 + turnover_loss_ratio * 0.2) * 100.0

            # 动态状态机更新决策
            if hub["status"] != "BALANCED_DIVERTED":  # 绕过人工分流保护锁
                if gravity_load_score >= 85.0:
                    hub["status"] = "CRITICAL"
                elif gravity_load_score >= 60.0:
                    hub["status"] = "HEAVY"
                else:
                    hub["status"] = "HEALTHY"

            # 填充渲染表格元数据
            self.station_table.setItem(idx, 0, QTableWidgetItem(hid))
            self.station_table.setItem(idx, 1, QTableWidgetItem(hub["name"]))
            self.station_table.setItem(idx, 2, QTableWidgetItem(f"{hub['capacity']} 件"))
            self.station_table.setItem(idx, 3, QTableWidgetItem(f"{hub['current_packages']} 件"))
            self.station_table.setItem(idx, 4, QTableWidgetItem(f"{hub['inbound_riders']} 人"))
            self.station_table.setItem(idx, 5, QTableWidgetItem(f"{hub['throughput_rate']:.1f}%"))

            # 独立色彩管理
            status_item = QTableWidgetItem()
            if hub["status"] == "CRITICAL":
                status_item.setText(f"🚨 严重过载 ({gravity_load_score:.1f}%)")
                status_item.setForeground(QColor("#EF4444"))
                critical_hubs_count += 1
            elif hub["status"] == "BALANCED_DIVERTED":
                status_item.setText(f"⚡ 动态分流 ({gravity_load_score:.1f}%)")
                status_item.setForeground(QColor("#3B82F6"))  # 蓝色分流保护色
            elif hub["status"] == "HEAVY":
                status_item.setText(f"⚠️ 负荷高企 ({gravity_load_score:.1f}%)")
                status_item.setForeground(QColor("#F59E0B"))
            else:
                status_item.setText(f"🟢 平稳常态 ({gravity_load_score:.1f}%)")
                status_item.setForeground(QColor("#10B981"))

            self.station_table.setItem(idx, 6, status_item)

        # 联动渲染大盘状态提示带
        if critical_hubs_count > 0:
            self.lbl_system_balance_status.setText(
                f"🚨 拓扑失衡：全网有 {critical_hubs_count} 个物流核心枢纽物理过载！系统已就绪，请下达路由分流指令！")
            self.lbl_system_balance_status.setStyleSheet("color: #EF4444; font-weight: bold; font-size: 13px;")
        else:
            self.lbl_system_balance_status.setText("🟢 全网静态物流节点重力分布均衡，周转效率健康。")
            self.lbl_system_balance_status.setStyleSheet("color: #10B981; font-weight: bold; font-size: 13px;")

    # ==================== 🛠️ 压力倒灌与流控路由调度决策链 ====================
    def action_trigger_station_package_stress(self):
        hub = self.hub_stations_pool[self.active_hub_id]
        hub["current_packages"] += 120
        self.push_audit_log("STRESS_TEST",
                            f"📦 爆仓高压注入：站点 [{self.active_hub_id}] 瞬时遭 120 件滞留件定向灌注，堆积量飙升至 {hub['current_packages']} 件")
        self.recalculate_station_gravity_load()

    def action_trigger_station_rider_stress(self):
        hub = self.hub_stations_pool[self.active_hub_id]
        hub["inbound_riders"] += 15
        self.push_audit_log("STRESS_TEST",
                            f"🚴 骑士集结流冲击：强制 15 名骑手前往 [{self.active_hub_id}] 进站接驳，场站高频人员摩擦加剧")
        self.recalculate_station_gravity_load()

    def action_trigger_active_load_balancing_routing(self):
        """
        工业级重力负载均衡干预：锁定处于高危状态的物理枢纽，一键重写路由，将后续新件边缘强行剥离分流至邻近网格
        """
        hub = self.hub_stations_pool[self.active_hub_id]
        hub["status"] = "BALANCED_DIVERTED"
        hub["throughput_rate"] = min(100.0, hub["throughput_rate"] + 15.0)  # 强行优化周转率
        self.push_audit_log("BALANCER",
                            f"⚡ 路由重构阻断：对物理核心枢纽 [{self.active_hub_id}] 实施动态负载均衡！后续进站订单分流至邻近空闲站点。")
        self.recalculate_station_gravity_load()

    def action_admin_clear_station_backlog(self):
        hub = self.hub_stations_pool[self.active_hub_id]
        hub["current_packages"] = int(hub["capacity"] * 0.2)
        hub["inbound_riders"] = 2
        hub["status"] = "HEALTHY"
        self.push_audit_log("ADMIN_CLEAN",
                            f"🧹 物理大疏通：超管强制调用绿色通道，站点 [{self.active_hub_id}] 积压件快速核销空仓清场完毕。")
        self.recalculate_station_gravity_load()

    # ==================== 🗄️ 视图联动与全局审计追溯线 ====================
    def event_table_row_focus_sync(self, item):
        row = item.row()
        hid = self.station_table.item(row, 0).text()
        self.active_hub_id = hid
        self.lbl_focus_hub.setText(f"聚焦站点：{hid} | {self.hub_stations_pool[hid]['name']}")
        self.push_audit_log("FOCUS", f"审查指针迁移：锁定追溯静态中转枢纽节点 ➔ [{hid}]")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")


def get_widget(user_info):
    """
    对接统一分布式大厅热插拔标准契约规范接口
    """
    return StationLoadMonitorModule(user_info)