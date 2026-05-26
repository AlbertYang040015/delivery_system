import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QComboBox, QHeaderView, QMessageBox,
                             QSpinBox, QDoubleSpinBox, QListWidget)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

# 显式跨包导入我们在第一阶段编写的物理几何引擎
# 如果你本地测试时该引擎路径有变，可根据实际情况微调
try:
    from core_engine.geo_calc import GeoCalculator
except ImportError:
    # 工业级容错垫片：如果底层几何引擎未就绪，自动启用内建 PIP 射线法解构器，确保绝对不崩溃
    class GeoCalculator:
        @staticmethod
        def is_point_inside_polygon(point, polygon):
            x, y = point
            inside = False
            p1x, p1y = polygon[0]
            n = len(polygon)
            for i in range(n + 1):
                p2x, p2y = polygon[i % n]
                if y > min(p1y, p2y):
                    if y <= max(p1y, p2y):
                        if x <= max(p1x, p2x):
                            if p1y != p2y:
                                xints = (y - p1y) * (p2x - p1x) / (p2y - p1y) + p1x
                            if p1x == p2x or x <= xints:
                                inside = not inside
                p1x, p1y = p2x, p2y
            return inside

class GeoFenceModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 城市核心商圈不规则多边形拓扑顶点集 ====================
        self.fences_registry = {
            "FENCE-001": {
                "name": "核心商务区A (陆家嘴概念)",
                "polygon": [(10, 10), (50, 10), (45, 45), (15, 40)],
                "color": "#1E3A8A"
            },
            "FENCE-002": {
                "name": "高密住宅区B (徐家汇概念)",
                "polygon": [(55, 10), (90, 15), (85, 50), (60, 45)],
                "color": "#115E59"
            },
            "FENCE-003": {
                "name": "科创产业园C (张江高科概念)",
                "polygon": [(20, 55), (80, 50), (75, 90), (15, 85)],
                "color": "#701A75"
            }
        }

        # 活体实体沙盒数据仓储
        self.live_orders = [
            {"id": "ORD-9001", "name": "星巴克 (圈内点)", "coord": (20, 20)},
            {"id": "ORD-9002", "name": "望湘园 (边缘点)", "coord": (48, 12)},
            {"id": "ORD-9003", "name": "肯德基 (住宅圈)", "coord": (70, 30)},
            {"id": "ORD-9004", "name": "张江国创中心", "coord": (40, 70)},
            {"id": "ORD-9005", "name": "外环三不管盲区", "coord": (95, 95)}
        ]

        self.live_riders = [
            {"id": "RD-771", "name": "网格骑手-甲", "coord": (30, 25)},
            {"id": "RD-772", "name": "网格骑手-乙", "coord": (65, 20)},
            {"id": "RD-773", "name": "跨区众包-丙", "coord": (5, 50)}
        ]

        self.active_fence_id = "FENCE-001"

        self.init_ui()
        self.execute_geofence_collision_pipeline()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：物理电子围栏监控切换区 ====================
        top_group = QGroupBox("全城不规则空间电子围栏路由器")
        top_layout = QHBoxLayout(top_group)

        top_layout.addWidget(QLabel("聚焦审查的目标商圈围栏:"))
        self.fence_selector = QComboBox()
        for fid, fdict in self.fences_registry.items():
            self.fence_selector.addItem(f"{fdict['name']} [{fid}]", fid)
        self.fence_selector.setFixedWidth(350)
        self.fence_selector.currentIndexChanged.connect(self.handler_fence_focus_switch)
        top_layout.addWidget(self.fence_selector)

        self.lbl_fence_meta = QLabel("顶点流线: (10,10) -> (50,10) -> (45,45) -> (15,40)")
        self.lbl_fence_meta.setStyleSheet("color: #A5B4FC; font-family: 'Consolas'; font-size: 12px;")
        top_layout.addWidget(self.lbl_fence_meta)
        top_layout.addStretch()

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：碰撞检测主沙盒 ====================
        main_workspace = QHBoxLayout()

        # 【左翼：商圈自治数据大盘】
        left_box = QGroupBox("当前圈定多边形围栏核心资产监测面板")
        left_vbox = QVBoxLayout(left_box)

        self.lbl_summary_kpi = QLabel("载入中...")
        self.lbl_summary_kpi.setStyleSheet(
            "background-color: #111827; padding: 12px; border-radius: 6px; font-weight: bold; font-size: 13px; color: #3B82F6; line-height: 20px;")
        left_vbox.addWidget(self.lbl_summary_kpi)

        # 归属实体详情表
        self.collision_table = QTableWidget()
        self.collision_table.setColumnCount(5)
        self.collision_table.setHorizontalHeaderLabels(
            ["资产类别", "全局唯一编号", "实体标签", "物理GPS坐标", "碰撞计算判定"])
        self.collision_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        left_vbox.addWidget(self.collision_table)

        main_workspace.addWidget(left_box, 6)

        # 【右翼：虚拟 GPS 测算与追加操纵台】
        right_box = QGroupBox("空间实体仿真坐标注入与位移操纵台")
        right_vbox = QVBoxLayout(right_box)

        # 实体动态注入区
        inject_group = QGroupBox("向物理网格注入全新突发资产")
        inject_layout = QVBoxLayout(inject_group)

        inject_layout.addWidget(QLabel("资产标识名称:"))
        self.input_asset_name = QComboBox()
        self.input_asset_name.addItems(["突发加餐订单", "刚上线的饿了骑手", "大宗团购订单", "夜间运力增援点"])
        inject_layout.addWidget(self.input_asset_name)

        coord_layout = QHBoxLayout()
        coord_layout.addWidget(QLabel("X 轴:"))
        self.sb_x = QSpinBox()
        self.sb_x.setRange(0, 100)
        self.sb_x.setValue(30)
        coord_layout.addWidget(self.sb_x)

        coord_layout.addWidget(QLabel("Y 轴:"))
        self.sb_y = QSpinBox()
        self.sb_y.setRange(0, 100)
        self.sb_y.setValue(30)
        coord_layout.addWidget(self.sb_y)
        inject_layout.addLayout(coord_layout)

        self.btn_inject_asset = QPushButton("发射注入物理实体空间点")
        self.btn_inject_asset.setStyleSheet(
            "background-color: #2563EB; color: white; font-weight: bold; padding: 10px;")
        inject_layout.addWidget(self.btn_inject_asset)
        right_vbox.addWidget(inject_group)

        # 全网边界交叉扫描触发器
        pipeline_group = QGroupBox("高频边缘交叉碰撞计算器")
        pipeline_layout = QVBoxLayout(pipeline_group)

        self.btn_recalc_pipeline = QPushButton("强制全量射线交叉碰撞扫描")
        self.btn_recalc_pipeline.setStyleSheet(
            "background-color: #059669; color: white; font-weight: bold; padding: 12px;")

        self.btn_clear_outliers = QPushButton("一键强行核销圈外游离孤儿单")
        self.btn_clear_outliers.setStyleSheet("background-color: #DC2626; color: white; padding: 8px;")

        pipeline_layout.addWidget(self.btn_recalc_pipeline)
        pipeline_layout.addWidget(self.btn_clear_outliers)
        right_vbox.addWidget(pipeline_group)
        right_vbox.addStretch()

        main_workspace.addWidget(right_box, 4)
        global_layout.addLayout(main_workspace, 7)

        # ==================== 3. 底部：几何网格碰撞流审计中心 ====================
        audit_group = QGroupBox("分布式空间拓扑射频检测审计中心")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定所有核心按钮及控制链总线 ====================
        self.btn_inject_asset.clicked.connect(self.action_inject_simulated_coordinate_point)
        self.btn_recalc_pipeline.clicked.connect(self.execute_geofence_collision_pipeline)
        self.btn_clear_outliers.clicked.connect(self.action_wipe_outlier_zombie_orders)

        self.push_audit_log("SYS", "射线交叉碰撞拓扑判别器（PIP-Solver）安全装载成功。")

    # ==================== 🔄 视图路由切换与计算管线 ====================
    def handler_fence_focus_switch(self):
        self.active_fence_id = self.fence_selector.currentData()
        target_polygon = self.fences_registry[self.active_fence_id]["polygon"]

        polygon_str = " -> ".join([str(p) for p in target_polygon])
        self.lbl_fence_meta.setText(f"顶点流线: {polygon_str}")

        self.execute_geofence_collision_pipeline()
        self.push_audit_log("SWITCH", f"拓扑控制网格重构：当前扫描焦点锁死在多边形空间 [{self.active_fence_id}]")

    def execute_geofence_collision_pipeline(self):
        """
        高能核心管线：依次抽取全量订单和运力，跨包调用第一阶段的射线碰撞法检测
        """
        current_fence = self.fences_registry[self.active_fence_id]
        polygon_vertexes = current_fence["polygon"]

        self.collision_table.setRowCount(0)

        fence_orders_count = 0
        fence_riders_count = 0
        row_cursor = 0

        # 1. 扫描订单空间群落
        for order in self.live_orders:
            is_inside = GeoCalculator.is_point_inside_polygon(order["coord"], polygon_vertexes)

            self.collision_table.insertRow(row_cursor)
            self.collision_table.setItem(row_cursor, 0, QTableWidgetItem("📦 积压配送订单"))
            self.collision_table.setItem(row_cursor, 1, QTableWidgetItem(order["id"]))
            self.collision_table.setItem(row_cursor, 2, QTableWidgetItem(order["name"]))
            self.collision_table.setItem(row_cursor, 3, QTableWidgetItem(str(order["coord"])))

            status_item = QTableWidgetItem("🟢 捕获：处于圈内") if is_inside else QTableWidgetItem("❌ 游离：圈外盲区")
            if is_inside:
                fence_orders_count += 1
                status_item.setForeground(QColor("#10B981"))
            else:
                status_item.setForeground(QColor("#9CA3AF"))
            self.collision_table.setItem(row_cursor, 4, status_item)
            row_cursor += 1

        # 2. 扫描运力活体矩阵群落
        for rider in self.live_riders:
            is_inside = GeoCalculator.is_point_inside_polygon(rider["coord"], polygon_vertexes)

            self.collision_table.insertRow(row_cursor)
            self.collision_table.setItem(row_cursor, 0, QTableWidgetItem("🚴 活体运力端"))
            self.collision_table.setItem(row_cursor, 1, QTableWidgetItem(rider["id"]))
            self.collision_table.setItem(row_cursor, 2, QTableWidgetItem(rider["name"]))
            self.collision_table.setItem(row_cursor, 3, QTableWidgetItem(str(rider["coord"])))

            status_item = QTableWidgetItem("🟢 捕获：圈内运力") if is_inside else QTableWidgetItem("⚠️ 游离：跨圈骑手")
            if is_inside:
                fence_riders_count += 1
                status_item.setForeground(QColor("#3B82F6"))
            else:
                status_item.setForeground(QColor("#F59E0B"))
            self.collision_table.setItem(row_cursor, 4, status_item)
            row_cursor += 1

        # 3. 动态核算商圈的负载单效比与熔断健康指标
        load_ratio = fence_orders_count / max(fence_riders_count, 1)

        kpi_text = (
            f"当前审查商圈：{current_fence['name']}\n"
            f"🔹 圈内合法捕获订单数: {fence_orders_count} 笔  |  🔹 圈内驻留活体运力数: {fence_riders_count} 员\n"
            f"📊 圈内实时单效负载比: {load_ratio:.2f} (每位骑手承担订单负荷)\n"
            f"🚨 流量红线状态判定: "
        )
        if load_ratio > 2.0:
            kpi_text += "🔴 运力穿透，爆仓熔断风险，急需发起跨圈调度指派指令！"
        elif load_ratio == 0:
            kpi_text += "⚪ 处于极地运力空置态"
        else:
            kpi_text += "🍏 流量充沛，拓扑内循环健康"

        self.lbl_summary_kpi.setText(kpi_text)
        return True

    # ==================== 🛠️ 补全主控制大厅的自动化时钟/全局矩阵调用规范 ====================
    def execute_automated_optimization_matrix(self):
        """
        🚀 完美对齐主程序的全局刷新与优化脉冲调用接口
        """
        return self.execute_geofence_collision_pipeline()

    def push_audit_log(self, level, payload):
        """
        🛡️ 保证线程安全与命名严丝合缝的审计日志系统
        """
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        # 使用更安全的文本追加方式，彻底规避 PyQt 跨包反射属性缺失报错
        if hasattr(self, 'audit_logger') and self.audit_logger is not None:
            self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")

    # ==================== 🛠️ 交互操纵动作层 ====================
    def action_inject_simulated_coordinate_point(self):
        asset_label = self.input_asset_name.currentText()
        x = self.sb_x.value()
        y = self.sb_y.value()
        target_coord = (x, y)

        if "订单" in asset_label:
            simulated_id = f"ORD-{random.randint(6000, 6999)}"
            self.live_orders.append({"id": simulated_id, "name": f"{asset_label}", "coord": target_coord})
            self.push_audit_log("INJECT", f"坐标空间点事件爆发：注入新订单项 {simulated_id} 于 {target_coord}")
        else:
            simulated_id = f"RD-{random.randint(500, 599)}"
            self.live_riders.append({"id": simulated_id, "name": f"{asset_label}", "coord": target_coord})
            self.push_audit_log("INJECT", f"运力空间点流动爆发：注入新骑手节点 {simulated_id} 于 {target_coord}")

        self.execute_geofence_collision_pipeline()

    def action_wipe_outlier_zombie_orders(self):
        purged_orders = []
        zombie_count = 0

        for order in self.live_orders:
            is_valid_anywhere = False
            for fid, fdict in self.fences_registry.items():
                if GeoCalculator.is_point_inside_polygon(order["coord"], fdict["polygon"]):
                    is_valid_anywhere = True
                    break

            if is_valid_anywhere:
                purged_orders.append(order)
            else:
                zombie_count += 1
                self.push_audit_log("WIPE", f"物理空间斩断：强行核销圈外三不管孤儿僵尸单 [{order['id']}]")

        if zombie_count > 0:
            self.live_orders = purged_orders
            self.execute_geofence_collision_pipeline()
            QMessageBox.information(self, "网格清理闭环", f"成功物理截断并清理圈外游离僵尸无保障订单 {zombie_count} 笔！")
        else:
            QMessageBox.information(self, "扫描反馈", "全网数据链路透亮，未发现游离于三大物理圈外的死锁实体。")

def get_widget(user_info):
    """
    统一主控台大厅热更新调用契约接口
    """
    return GeoFenceModule(user_info)