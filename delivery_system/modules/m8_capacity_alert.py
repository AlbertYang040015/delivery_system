import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QHeaderView, QMessageBox, QProgressBar,
                             QFrame)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor


class CapacityAlertModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 空间容量饱和度分布式监控内存池 ====================
        self.grid_zones_pool = {
            "ZONE-A": {"name": "中心核心商圈 (高密区)", "orders": 45, "riders": 15, "delayed": 2, "status": "NORMAL",
                       "saturation": 0.0},
            "ZONE-B": {"name": "科技园区网格 (写字楼)", "orders": 120, "riders": 14, "delayed": 18, "status": "ALERT",
                       "saturation": 0.0},
            "ZONE-C": {"name": "南部住宅片区 (生活圈)", "orders": 15, "riders": 20, "delayed": 0, "status": "NORMAL",
                       "saturation": 0.0},
            "ZONE-D": {"name": "东部高铁枢纽 (极高压)", "orders": 195, "riders": 16, "delayed": 42, "status": "MELTED",
                       "saturation": 0.0},
            "ZONE-E": {"name": "西部滨海景区 (稀疏网)", "orders": 8, "riders": 5, "delayed": 0, "status": "NORMAL",
                       "saturation": 0.0}
        }

        self.active_zone_id = "ZONE-A"

        self.init_ui()
        self.recalculate_saturation_matrix()
        self.activate_asynchronous_alert_sentinel()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：焦点审查网格锚点 ====================
        top_group = QGroupBox("当前高危聚焦审查的网格空间节点")
        top_layout = QHBoxLayout(top_group)

        self.lbl_focus_zone = QLabel("聚焦商圈：ZONE-A | 中心核心商圈 (高密区)")
        self.lbl_focus_zone.setStyleSheet("font-size: 14px; font-weight: bold; color: #3B82F6;")
        top_layout.addWidget(self.lbl_focus_zone)
        top_layout.addStretch()

        self.lbl_global_status_banner = QLabel("全网空间网格状态：安全健康")
        self.lbl_global_status_banner.setStyleSheet("font-weight: bold; color: #10B981; font-size: 13px;")
        top_layout.addWidget(self.lbl_global_status_banner)

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：运力过载仿真监控大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：分布式网格空间过载核心大盘】
        left_box = QGroupBox("全网分布式空间网格容量过载集群监测墙")
        left_vbox = QVBoxLayout(left_box)

        self.alert_table = QTableWidget()
        self.alert_table.setColumnCount(6)
        self.alert_table.setHorizontalHeaderLabels(
            ["商圈ID", "商圈网格地理名称", "在途实时单量", "活跃在线运力", "人均背单负载", "预警容量状态"])
        self.alert_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.alert_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.alert_table.itemClicked.connect(self.event_table_row_focus_sync)
        left_vbox.addWidget(self.alert_table)

        workspace_layout.addWidget(left_box, 7)

        # 【右翼：过载极限压力注入与干预熔断操纵杆】
        right_box = QGroupBox("空间压力注入与危机阻断操纵杆")
        right_vbox = QVBoxLayout(right_box)

        # 压力投射区
        stress_group = QGroupBox("高压突发流量定向瞬时投射")
        stress_layout = QVBoxLayout(stress_group)
        self.btn_inject_orders = QPushButton("🔥 定向轰炸：瞬间注入 40 笔爆单请求")
        self.btn_inject_orders.setStyleSheet("background-color: #EA580C; color: white; font-weight: bold;")
        self.btn_flee_riders = QPushButton("💨 运力流失：强退当前网格 4 名骑手")
        self.btn_flee_riders.setStyleSheet("background-color: #7C3AED; color: white;")
        stress_layout.addWidget(self.btn_inject_orders)
        stress_layout.addWidget(self.btn_flee_riders)
        right_vbox.addWidget(stress_group)

        # 超管应急强行熔断防线
        admin_group = QGroupBox("超管红线应急干预指令")
        admin_layout = QVBoxLayout(admin_group)
        self.btn_force_melt = QPushButton("🛑 强力介入：对该商圈执行物理限流熔断")
        self.btn_force_melt.setStyleSheet("background-color: #DC2626; color: white; font-weight: bold; padding: 10px;")
        self.btn_force_rescue = QPushButton("🟢 跨圈调拨：无条件从邻圈增援 8 名运力")
        self.btn_force_rescue.setStyleSheet("background-color: #059669; color: white;")
        admin_layout.addWidget(self.btn_force_melt)
        admin_layout.addWidget(self.btn_force_rescue)
        right_vbox.addWidget(admin_group)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 3)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路预警追溯审计 ====================
        audit_group = QGroupBox("商圈容量预警矩阵（CapacityAlert-Kernel）高频流式审计日志")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定全量动作事件交互总线 ====================
        self.btn_inject_orders.clicked.connect(self.action_trigger_target_grid_order_stress)
        self.btn_flee_riders.clicked.connect(self.action_trigger_target_grid_rider_flee)
        self.btn_force_melt.clicked.connect(self.action_admin_absolute_grid_melt)
        self.btn_force_rescue.clicked.connect(self.action_admin_absolute_grid_rescue)

        self.push_audit_log("SYS", "商圈网格容量过载监测内核装载完毕。预警红线切入实时侦听。")

    # ==================== 🔄 异步高频自动化监控哨兵（波动仿真） ====================
    def activate_asynchronous_alert_sentinel(self):
        """
        开启周期为 3 秒的异步智能动态检测线，动态调整各商圈单量，模拟真实波动的配送世界
        """
        self.alert_timer = QTimer(self)
        self.alert_timer.timeout.connect(self.kernel_grid_asynchronous_sentinel_loop)
        self.alert_timer.start(3000)

    def kernel_grid_asynchronous_sentinel_loop(self):
        # 模拟常态化单量自然派发消纳与演变
        for zid, zone in self.grid_zones_pool.items():
            if zone["status"] == "MELTED":
                # 熔断区：不再接入新单，且运力拼命消纳积压订单
                zone["orders"] = max(0, zone["orders"] - random.randint(3, 7))
            else:
                # 常态区：单量随机波动
                zone["orders"] = max(5, zone["orders"] + random.randint(-4, 6))

            # 动态模拟超时单的变化
            if zone["orders"] > (zone["riders"] * 5):
                zone["delayed"] = min(zone["orders"], zone["delayed"] + random.randint(1, 3))
            else:
                zone["delayed"] = max(0, zone["delayed"] - random.randint(1, 2))

        self.recalculate_saturation_matrix()

    # ==================== 🧠 核心算法层：空间容量加权饱和度矩阵清算 ====================
    def recalculate_saturation_matrix(self):
        """
        硬核容量算法：多维饱和度矩阵解构器。
        Saturation = (订单数 / (骑手值 * 核心物理天花板 8 单)) * 70% + (超时单 / 订单数) * 30%
        """
        self.alert_table.setRowCount(len(self.grid_zones_pool))
        melted_count = 0

        for idx, (zid, zone) in enumerate(self.grid_zones_pool.items()):
            # 计算基础人均负载
            avg_load = zone["orders"] / max(zone["riders"], 1)

            # 运行加权公式解构物理容量
            cap_ratio = min(1.0, zone["orders"] / (max(zone["riders"], 1) * 8.0))
            delay_ratio = zone["delayed"] / max(zone["orders"], 1)

            saturation_val = (cap_ratio * 0.7 + delay_ratio * 0.3) * 100.0
            zone["saturation"] = saturation_val

            # 依据数值阈值自动触发状态机升级降级变更
            if zone["status"] != "MANUAL_MELTED":  # 绕过人工锁
                if saturation_val >= 90.0:
                    zone["status"] = "MELTED"
                    melted_count += 1
                elif saturation_val >= 70.0:
                    zone["status"] = "ALERT"
                else:
                    zone["status"] = "NORMAL"

            # 渲染大盘各行信息
            self.alert_table.setItem(idx, 0, QTableWidgetItem(zid))
            self.alert_table.setItem(idx, 1, QTableWidgetItem(zone["name"]))
            self.alert_table.setItem(idx, 2, QTableWidgetItem(f"{zone['orders']} 单"))
            self.alert_table.setItem(idx, 3, QTableWidgetItem(f"{zone['riders']} 员"))
            self.alert_table.setItem(idx, 4, QTableWidgetItem(f"{avg_load:.1f} 单/人"))

            # 精细化渲染状态标签与其专属保护色
            status_item = QTableWidgetItem()
            if zone["status"] in ["MELTED", "MANUAL_MELTED"]:
                status_item.setText(f"🛑 熔断限流 ({saturation_val:.1f}%)")
                status_item.setForeground(QColor("#EF4444"))
                melted_count += 1
            elif zone["status"] == "ALERT":
                status_item.setText(f"⚠️ 过载预警 ({saturation_val:.1f}%)")
                status_item.setForeground(QColor("#F59E0B"))
            else:
                status_item.setText(f"🟢 健康常态 ({saturation_val:.1f}%)")
                status_item.setForeground(QColor("#10B981"))

            self.alert_table.setItem(idx, 5, status_item)

        # 联动更新顶部控制大横幅
        if melted_count > 0:
            self.lbl_global_status_banner.setText(
                f"🚨 全网网格危机快照：当前有 {melted_count} 个商圈陷入严重运力瘫痪，请启动降级控流！")
            self.lbl_global_status_banner.setStyleSheet("color: #EF4444; font-weight: bold; font-size: 13px;")
        else:
            self.lbl_global_status_banner.setText("🟢 全网网格平稳运行，供需容量处于健康水位域。")
            self.lbl_global_status_banner.setStyleSheet("color: #10B981; font-weight: bold; font-size: 13px;")

    # ==================== 🛠️ 压力注入与强行熔断决策权 ====================
    def action_trigger_target_grid_order_stress(self):
        """
        高能高压投射：瞬间给目标节点灌入40个突发订单，人为引爆容量过载
        """
        zone = self.grid_zones_pool[self.active_zone_id]
        zone["orders"] += 40
        self.push_audit_log("STRESS_TEST",
                            f"🔥 强压投射现场：对商圈 [{self.active_zone_id}] 实施突发流量强力灌注，在途订单激增至 {zone['orders']} 单")
        self.recalculate_saturation_matrix()

    def action_trigger_target_grid_rider_flee(self):
        zone = self.grid_zones_pool[self.active_zone_id]
        zone["riders"] = max(1, zone["riders"] - 4)
        self.push_audit_log("STRESS_TEST",
                            f"⚠️ 运力抽干：商圈 [{self.active_zone_id}] 发生恶意骑手强退潮，当前在线运力锐减至 {zone['riders']} 人")
        self.recalculate_saturation_matrix()

    def action_admin_absolute_grid_melt(self):
        """
        超管核心强制介入：直接对目标网格进行空间硬断路，拦截一切外来订单
        """
        zone = self.grid_zones_pool[self.active_zone_id]
        zone["status"] = "MANUAL_MELTED"
        self.push_audit_log("OVERRIDE",
                            f"🛑 超管断路器触发：对商圈 [{self.active_zone_id}] 实施了物理网格无条件封锁熔断限制！")
        self.recalculate_saturation_matrix()

    def action_admin_absolute_grid_rescue(self):
        zone = self.grid_zones_pool[self.active_zone_id]
        zone["riders"] += 8
        if zone["status"] == "MANUAL_MELTED":
            zone["status"] = "NORMAL"
        self.push_audit_log("OVERRIDE",
                            f"增援大赦令：成功向商圈 [{self.active_zone_id}] 紧急定向跨圈调拨 8 名骑手，网格容量上限强行拉高！")
        self.recalculate_saturation_matrix()

    # ==================== 🗄️ 视图联动与审计追踪线 ====================
    def event_table_row_focus_sync(self, item):
        row = item.row()
        zid = self.alert_table.item(row, 0).text()
        self.active_zone_id = zid
        self.lbl_focus_zone.setText(f"聚焦商圈：{zid} | {self.grid_zones_pool[zid]['name']}")
        self.push_audit_log("FOCUS", f"监控指针迁移：聚焦追踪高危空间网格节点 ➔ [{zid}]")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")


def get_widget(user_info):
    """
    对接统一热更新大厅标准接口规范契约
    """
    return CapacityAlertModule(user_info)