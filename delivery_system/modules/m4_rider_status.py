import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QComboBox, QHeaderView, QMessageBox,
                             QListWidget, QFrame)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor


class RiderStatusFSMModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # 严格定义有限状态机（FSM）的可行域转移矩阵防火墙
        self.fsm_transition_matrix = {
            "OFFLINE": ["IDLE"],
            "IDLE": ["OFFLINE", "ACCEPTING", "RESTING"],
            "ACCEPTING": ["IDLE", "DELIVERING", "SUSPENDED"],
            "DELIVERING": ["ACCEPTING", "IDLE", "SUSPENDED"],
            "RESTING": ["IDLE", "OFFLINE"],
            "SUSPENDED": ["IDLE", "OFFLINE"]
        }

        # 状态别名中文字典映射
        self.status_meta_map = {
            "OFFLINE": {"label": "⚫ 离线休眠", "color": "#6B7280"},
            "IDLE": {"label": "🟢 空闲就绪", "color": "#10B981"},
            "ACCEPTING": {"label": "🔵 听单指派中", "color": "#3B82F6"},
            "DELIVERING": {"label": "🟠 携单配送中", "color": "#F59E0B"},
            "RESTING": {"label": "🟣 歇业小憩", "color": "#8B5CF6"},
            "SUSPENDED": {"label": "🔴 风控挂起/封禁", "color": "#EF4444"}
        }

        # 内存数据存储层：活体运力状态机监控池
        self.riders_fsm_pool = {
            "RD-201": {"name": "张兵 (金牌先锋)", "status": "IDLE", "load": 0, "heartbeat": time.time(), "violation_score": 0},
            "RD-202": {"name": "李强 (同城重载)", "status": "DELIVERING", "load": 4, "heartbeat": time.time(), "violation_score": 0},
            "RD-203": {"name": "王飞 (众包游骑)", "status": "ACCEPTING", "load": 1, "heartbeat": time.time(), "violation_score": 2},
            "RD-204": {"name": "赵六 (新签挂载)", "status": "OFFLINE", "load": 0, "heartbeat": time.time() - 30, "violation_score": 0},
            "RD-205": {"name": "钱七 (疑似黄牛)", "status": "SUSPENDED", "load": 0, "heartbeat": time.time(), "violation_score": 12}
        }

        self.active_rider_id = "RD-201"

        self.init_ui()
        self.refresh_fsm_monitor_board()
        self.activate_fsm_heartbeat_sentinel()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：FSM 数据流变切换锚点 ====================
        top_group = QGroupBox("活体运力状态机生命周期调度器")
        top_layout = QHBoxLayout(top_group)

        top_layout.addWidget(QLabel("聚焦审查的骑手实体:"))
        self.rider_selector = QComboBox()
        for rid, rdata in self.riders_fsm_pool.items():
            self.rider_selector.addItem(f"{rdata['name']} [{rid}]", rid)
        self.rider_selector.setFixedWidth(300)
        self.rider_selector.currentIndexChanged.connect(self.handler_rider_fsm_switch)
        top_layout.addWidget(self.rider_selector)

        self.lbl_fsm_summary = QLabel("内核状态锁定：IDLE")
        self.lbl_fsm_summary.setStyleSheet("color: #10B981; font-weight: bold; font-size: 14px;")
        top_layout.addWidget(self.lbl_fsm_summary)
        top_layout.addStretch()

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：状态机操纵大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：全网活体 FSM 核心资产盘面】
        left_box = QGroupBox("在线运力集群状态机生命周期全景监测墙")
        left_vbox = QVBoxLayout(left_box)

        self.fsm_table = QTableWidget()
        self.fsm_table.setColumnCount(6)
        self.fsm_table.setHorizontalHeaderLabels(
            ["骑手唯一标识", "实名认证标签", "当前生命周期状态", "当前挂接负载", "最后心跳时戳", "风控违规扣分"])
        self.fsm_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.fsm_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.fsm_table.itemClicked.connect(self.event_table_row_focus_sync)
        left_vbox.addWidget(self.fsm_table)

        workspace_layout.addWidget(left_box, 6)

        # 【右翼：确定性有限状态机强制转移矩阵拨动盘】
        right_box = QGroupBox("FSM 状态机合规跃迁与强制风控介入操纵杆")
        right_vbox = QVBoxLayout(right_box)

        transition_group = QGroupBox("合规状态机动作发射器")
        transition_layout = QVBoxLayout(transition_group)

        self.btn_to_idle = QPushButton("上线就绪 (➔ IDLE)")
        self.btn_to_accept = QPushButton("开启听单 (➔ ACCEPTING)")
        self.btn_to_deliver = QPushButton("确认切配送 (➔ DELIVERING)")
        self.btn_to_rest = QPushButton("申请小憩 (➔ RESTING)")
        self.btn_to_offline = QPushButton("强制下线 (➔ OFFLINE)")

        transition_layout.addWidget(self.btn_to_idle)
        transition_layout.addWidget(self.btn_to_accept)
        transition_layout.addWidget(self.btn_to_deliver)
        transition_layout.addWidget(self.btn_to_rest)
        transition_layout.addWidget(self.btn_to_offline)
        right_vbox.addWidget(transition_group)

        # 超级管理员重度风控干预区
        admin_risk_group = QGroupBox("超管红线风控干预（强制熔断阻断）")
        admin_risk_layout = QVBoxLayout(admin_risk_group)

        self.btn_force_suspend = QPushButton("⚠️ 强制限单/锁定风控节点 (➔ SUSPENDED)")
        self.btn_force_suspend.setStyleSheet("background-color: #DC2626; color: white; font-weight: bold; padding: 10px;")

        self.btn_reset_violation = QPushButton("核销风控扣分并下发解除令")
        self.btn_reset_violation.setStyleSheet("background-color: #1E3A8A; color: white;")

        admin_risk_layout.addWidget(self.btn_force_suspend)
        admin_risk_layout.addWidget(self.btn_reset_violation)
        right_vbox.addWidget(admin_risk_group)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 4)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：状态机流变审计日志 ====================
        audit_group = QGroupBox("有限状态机（FSM-Kernel）流式变迁与审计追溯日志")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定动作事件至状态机引擎总线 ====================
        self.btn_to_idle.clicked.connect(lambda: self.execute_state_transition_firewall("IDLE"))
        self.btn_to_accept.clicked.connect(lambda: self.execute_state_transition_firewall("ACCEPTING"))
        self.btn_to_deliver.clicked.connect(lambda: self.execute_state_transition_firewall("DELIVERING"))
        self.btn_to_rest.clicked.connect(lambda: self.execute_state_transition_firewall("RESTING"))
        self.btn_to_offline.clicked.connect(lambda: self.execute_state_transition_firewall("OFFLINE"))
        self.btn_force_suspend.clicked.connect(self.action_admin_absolute_suspension)
        self.btn_reset_violation.clicked.connect(self.action_admin_pardon_clearance)

        self.push_audit_log("SYS", "有限状态机多轨隔离防火墙初始化完毕。有限流转控制线就绪。")

    def activate_fsm_heartbeat_sentinel(self):
        self.sentinel_timer = QTimer(self)
        self.sentinel_timer.timeout.connect(self.kernel_fsm_asynchronous_sentinel_loop)
        self.sentinel_timer.start(4000)

    def kernel_fsm_asynchronous_sentinel_loop(self):
        render_flag = False
        current_time = time.time()

        for rid, rider in self.riders_fsm_pool.items():
            if rider["status"] == "ACCEPTING" and rider["load"] == 0 and (current_time - rider["heartbeat"] > 10):
                rider["status"] = "IDLE"
                rider["heartbeat"] = current_time
                render_flag = True
                self.push_audit_log("SENTINEL", f"运力节点 [{rid}] 听单超时闲置，状态机引擎自动执行软降级 ➔ IDLE")

            if rider["status"] == "DELIVERING" and rider["load"] == 0:
                rider["status"] = "IDLE"
                rider["heartbeat"] = current_time
                render_flag = True
                self.push_audit_log("SENTINEL", f"运力节点 [{rid}] 多联单清空核销，生命周期状态自动收拢 ➔ IDLE")

            if rider["violation_score"] >= 10 and rider["status"] != "SUSPENDED":
                rider["status"] = "SUSPENDED"
                rider["heartbeat"] = current_time
                render_flag = True
                self.push_audit_log("SECURITY", f"🚨 核心红线触发现场：运力节点 [{rid}] 扣分达 {rider['violation_score']} 分，触发风控爆破阻断 ➔ SUSPENDED")

        if render_flag:
            self.refresh_fsm_monitor_board()

    def execute_state_transition_firewall(self, target_state):
        rider = self.riders_fsm_pool[self.active_rider_id]
        current_state = rider["status"]

        if current_state == target_state:
            return

        allowed_transitions = self.fsm_transition_matrix.get(current_state, [])
        if target_state not in allowed_transitions:
            self.push_audit_log("REJECT", f"❌ 状态机流转拒绝：不允许从 [{current_state}] 强跃迁至 [{target_state}]。未命中合法转移矩阵通道。")
            QMessageBox.critical(self, "FSM 跃迁违规", f"状态机安全红线拦截：\n当前运力节点处于 [{current_state}]，无法直接跳跃至 [{target_state}]！")
            return

        if current_state == "DELIVERING" and target_state in ["IDLE", "OFFLINE", "RESTING"] and rider["load"] > 0:
            self.push_audit_log("REJECT", f"❌ 业务锁拦截：骑手 [{self.active_rider_id}] 身上仍有 {rider['load']} 笔在途订单未履约，状态机拒绝闭环！")
            QMessageBox.warning(self, "业务链未闭环", "运力阻断：该骑手当前正处于携单送件中，必须等订单全部核销！")
            return

        rider["status"] = target_state
        rider["heartbeat"] = time.time()

        self.push_audit_log("FSM_MUTATE", f"🟢 [跃迁成功] 节点 [{self.active_rider_id}]: {current_state} ===➔ {target_state}")
        self.refresh_fsm_monitor_board()

    def action_admin_absolute_suspension(self):
        rider = self.riders_fsm_pool[self.active_rider_id]
        old_state = rider["status"]
        rider["status"] = "SUSPENDED"
        rider["violation_score"] += 5
        rider["heartbeat"] = time.time()
        self.push_audit_log("OVERRIDE", f"🚨 超管无条件接管：对运力端 [{self.active_rider_id}] 实施了物理风控锁死阻断（{old_state} ➔ SUSPENDED）")
        self.refresh_fsm_monitor_board()

    def action_admin_pardon_clearance(self):
        rider = self.riders_fsm_pool[self.active_rider_id]
        rider["violation_score"] = 0
        if rider["status"] == "SUSPENDED":
            rider["status"] = "IDLE"
            self.push_audit_log("OVERRIDE", f"风控大赦令：解除对节点 [{self.active_rider_id}] 的挂起锁，状态机软复位 ➔ IDLE")
        else:
            self.push_audit_log("OVERRIDE", f"超管校准：对节点 [{self.active_rider_id}] 的风控扣分进行了无条件归零清擦")
        self.refresh_fsm_monitor_board()

    def handler_rider_fsm_switch(self):
        self.active_rider_id = self.rider_selector.currentData()
        self.refresh_fsm_monitor_board()
        self.push_audit_log("FOCUS", f"监视视角迁移：聚焦全景状态机指针 ➔ [{self.active_rider_id}]")

    def event_table_row_focus_sync(self, item):
        row = item.row()
        rid = self.fsm_table.item(row, 0).text()
        idx = self.rider_selector.findData(rid)
        if idx >= 0:
            self.rider_selector.setCurrentIndex(idx)

    def refresh_fsm_monitor_board(self):
        self.fsm_table.setRowCount(len(self.riders_fsm_pool))
        for idx, (rid, rdata) in enumerate(self.riders_fsm_pool.items()):
            self.fsm_table.setItem(idx, 0, QTableWidgetItem(rid))
            self.fsm_table.setItem(idx, 1, QTableWidgetItem(rdata["name"]))

            meta = self.status_meta_map.get(rdata["status"], {"label": rdata["status"], "color": "#FFFFFF"})
            status_item = QTableWidgetItem(meta["label"])
            status_item.setForeground(QColor(meta["color"]))
            self.fsm_table.setItem(idx, 2, status_item)

            self.fsm_table.setItem(idx, 3, QTableWidgetItem(f"{rdata['load']} 单"))
            readable_time = time.strftime('%H:%M:%S', time.localtime(rdata["heartbeat"]))
            self.fsm_table.setItem(idx, 4, QTableWidgetItem(readable_time))

            violation_item = QTableWidgetItem(f"{rdata['violation_score']} 分")
            if rdata["violation_score"] >= 10:
                violation_item.setForeground(QColor("#EF4444"))
                violation_item.setText(f"{rdata['violation_score']} 分 [已爆表]")
            self.fsm_table.setItem(idx, 5, violation_item)

        active_rider = self.riders_fsm_pool[self.active_rider_id]
        active_meta = self.status_meta_map.get(active_rider["status"], {"label": active_rider["status"]})
        self.lbl_fsm_summary.setText(f"操作主体状态机快照：{active_meta['label']}  | 运载负载：{active_rider['load']}单")
        self.lbl_fsm_summary.setStyleSheet(
            f"color: {self.status_meta_map.get(active_rider['status'])['color']}; font-weight: bold; font-size: 14px;")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        if hasattr(self, 'audit_logger') and self.audit_logger is not None:
            self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")

    # ==================== 🛠️ 补全主大厅全局时钟轮询接口 ====================
    def execute_automated_optimization_matrix(self):
        """ 主大厅全局时钟轮询接口，定时刷新防线心跳 """
        # 顺便让表格里的最后心跳时戳动起来，增加物理仿真感
        for rid, rider in self.riders_fsm_pool.items():
            if rider["status"] != "OFFLINE" and random.random() > 0.7:
                rider["heartbeat"] = time.time()
        self.refresh_fsm_monitor_board()
        return True


# ==================== 🚀 修复缩进后的反射契约接口 ====================
def get_widget(user_info):
    """
    统一分布式大厅热插拔标准契约规范接口（已严格对齐缩进）
    """
    return RiderStatusFSMModule(user_info)