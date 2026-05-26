import time
import random
import itertools
import math
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QComboBox, QHeaderView, QMessageBox,
                             QListWidget, QProgressBar)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor

# 显式导入基础设施层与核心空间算法引擎
from core_engine.geo_calc import GeoCalculator


class RouteOptimizationModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # 当前视图聚焦的骑手运力节点指针
        self.active_rider_id = "RD-901"

        # 仿真多联单任务池原型仓储 (包含取件和送件的坐标拓扑)
        # 物理坐标定义在 0~100 的城市二维网格内
        self.task_manifest = {
            "RD-901": [
                {"order_id": "ORD-501", "type": "PICK", "location": "麦当劳 (万象城店)", "coord": (10, 20),
                 "eta_limit": 30},
                {"order_id": "ORD-501", "type": "DELIVER", "location": "幸福小区 3号楼", "coord": (15, 45),
                 "eta_limit": 45},
                {"order_id": "ORD-502", "type": "PICK", "location": "真功夫 (步行街店)", "coord": (5, 15),
                 "eta_limit": 25},
                {"order_id": "ORD-502", "type": "DELIVER", "location": "财富金融中心 A座", "coord": (35, 25),
                 "eta_limit": 50},
                {"order_id": "ORD-503", "type": "PICK", "location": "喜茶 (大悦城店)", "coord": (22, 12),
                 "eta_limit": 35},
                {"order_id": "ORD-503", "type": "DELIVER", "location": "新天地写字楼 B单元", "coord": (40, 50),
                 "eta_limit": 60}
            ],
            "RD-902": [
                {"order_id": "ORD-601", "type": "PICK", "location": "肯德基 (火车站店)", "coord": (45, 45),
                 "eta_limit": 20},
                {"order_id": "ORD-601", "type": "DELIVER", "location": "铁道部家属院", "coord": (55, 65),
                 "eta_limit": 40}
            ],
            "RD-903": []  # 空闲节点沙盒
        }

        # 骑手当前的实时物理GPS位置锚定
        self.rider_gps_anchors = {
            "RD-901": (12, 10),
            "RD-902": (40, 42),
            "RD-903": (25, 25)
        }

        # 运行期维护的当前路径序列缓存
        self.current_sequence = list(self.task_manifest[self.active_rider_id])

        self.init_ui()
        self.refresh_rider_context_workflow()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：多航路运力节点切换控制架 ====================
        top_bar_group = QGroupBox("网格化活体运力节点聚焦选择器")
        top_bar_layout = QHBoxLayout(top_bar_group)

        top_bar_layout.addWidget(QLabel("当前审查的目标骑手:"))
        self.rider_selector = QComboBox()
        self.rider_selector.addItem("张兵 (RD-901) - 当前绑定 3 联单 (6节点)", "RD-901")
        self.rider_selector.addItem("李强 (RD-902) - 当前绑定 1 联单 (2节点)", "RD-902")
        self.rider_selector.addItem("王飞 (RD-903) - 当前暂无挂单挂接", "RD-903")
        self.rider_selector.setFixedWidth(320)
        self.rider_selector.currentIndexChanged.connect(self.handler_rider_focus_switch)
        top_bar_layout.addWidget(self.rider_selector)

        self.lbl_gps_status = QLabel("当前GPS坐标锚定: (12, 10)")
        self.lbl_gps_status.setStyleSheet("color: #3B82F6; font-weight: bold;")
        top_bar_layout.addWidget(self.lbl_gps_status)
        top_bar_layout.addStretch()

        global_layout.addWidget(top_bar_group, 1)

        # ==================== 2. 中部：多联单路径拓扑序列主战大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：当前运行路径拓扑图谱（表格视图）】
        left_box = QGroupBox("当前执行序列空间拓扑流线 (默认无序挂单状态)")
        left_vbox = QVBoxLayout(left_box)

        self.sequence_table = QTableWidget()
        self.sequence_table.setColumnCount(6)
        self.sequence_table.setHorizontalHeaderLabels(
            ["执行次序", "关联单号", "节点拓扑属性", "地理网格标签", "物理GPS坐标", "动态时效剩余"])
        self.sequence_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.sequence_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        left_vbox.addWidget(self.sequence_table)

        # 手动次序微调干预条
        manual_adjust_bar = QHBoxLayout()
        self.btn_move_up = QPushButton("▲ 行程次序前移")
        self.btn_move_down = QPushButton("▼ 行程次序后移")
        self.btn_inject_task = QPushButton("+ 动态追加突发联单")
        manual_adjust_bar.addWidget(self.btn_move_up)
        manual_adjust_bar.addWidget(self.btn_move_down)
        manual_adjust_bar.addWidget(self.btn_inject_task)
        left_vbox.addLayout(manual_adjust_bar)

        workspace_layout.addWidget(left_box, 6)

        # 【右翼：时效预算开销与时空损耗看板】
        right_box = QGroupBox("解构决策核心：时空损耗与预算收益对比看板")
        right_vbox = QVBoxLayout(right_box)

        # 预估里程看板
        distance_group = QGroupBox("全序列累积空间摩擦总里程预估")
        dist_layout = QVBoxLayout(distance_group)
        self.lbl_total_distance = QLabel("0.00 公里")
        self.lbl_total_distance.setStyleSheet("font-size: 24px; font-weight: bold; color: #F59E0B; padding: 5px;")
        self.lbl_total_distance.setAlignment(Qt.AlignmentFlag.AlignCenter)
        dist_layout.addWidget(self.lbl_total_distance)
        right_vbox.addWidget(distance_group)

        # 时效崩盘风险度进度条
        risk_group = QGroupBox("多联单整体超期崩盘风险度评级")
        risk_layout = QVBoxLayout(risk_group)
        self.risk_progress = QProgressBar()
        self.risk_progress.setRange(0, 100)
        self.risk_progress.setValue(0)
        self.risk_progress.setFixedHeight(18)
        risk_layout.addWidget(self.risk_progress)
        right_vbox.addWidget(risk_group)

        # 核心算法迭代触发中枢
        algo_group = QGroupBox("高级路径规划算法迭代触发中枢")
        algo_layout = QVBoxLayout(algo_group)

        self.btn_solve_greedy = QPushButton("点火：自适应贪心时空收敛算法")
        self.btn_solve_greedy.setStyleSheet(
            "background-color: #059669; color: white; font-weight: bold; padding: 12px; font-size: 13px;")

        self.btn_solve_brute = QPushButton("超算：全排列时间窗绝对最优解演算")
        self.btn_solve_brute.setStyleSheet(
            "background-color: #7C3AED; color: white; font-weight: bold; padding: 12px; font-size: 13px;")

        algo_layout.addWidget(self.btn_solve_greedy)
        algo_layout.addWidget(self.btn_solve_brute)
        right_vbox.addWidget(algo_group)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 4)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路流文本路径优化审计中心 ====================
        audit_group = QGroupBox("分布式航路求解器（TSP-Solver）流式审计日志")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定全量按钮交互事件总线 ====================
        self.btn_move_up.clicked.connect(lambda: self.action_manual_sequence_shift(-1))
        self.btn_move_down.clicked.connect(lambda: self.action_manual_sequence_shift(1))
        self.btn_inject_task.clicked.connect(self.action_inject_sudden_multi_order)
        self.btn_solve_greedy.clicked.connect(self.execute_greedy_approximation_solver)
        self.btn_solve_brute.clicked.connect(self.execute_brute_force_time_window_solver)

        self.push_audit_log("SYS", "路径求解核心引擎装载完毕。航路拓扑控制线已进入就绪监听状态。")

    # ==================== 🔄 视图重绘与业务逻辑流绑定 ====================
    def handler_rider_focus_switch(self):
        self.active_rider_id = self.rider_selector.currentData()
        current_gps = self.rider_gps_anchors[self.active_rider_id]
        self.lbl_gps_status.setText(f"当前GPS坐标锚定: {current_gps}")

        # 同步重置重装当前骑手的航路路径序列缓存
        self.current_sequence = list(self.task_manifest[self.active_rider_id])
        self.refresh_rider_context_workflow()
        self.push_audit_log("SWITCH", f"数据游标重映射：当前聚焦运力端指向线程 [{self.active_rider_id}]")

    def refresh_rider_context_workflow(self):
        """
        全量重新结算并刷新表格视图、动态计算预估损耗与死线指标
        """
        self.sequence_table.setRowCount(len(self.current_sequence))

        # 如果空单，指标清零直接斩断后续计算
        if not self.current_sequence:
            self.lbl_total_distance.setText("0.00 公里")
            self.risk_progress.setValue(0)
            self.risk_progress.setFormat("无挂载航路")
            return

        current_gps = self.rider_gps_anchors[self.active_rider_id]
        accumulated_dist = 0.0
        last_node_coord = current_gps

        highest_risk_deficit = 0
        any_node_collapsed = False

        # 迭代物理路径节点，深度动态代入第一阶段的空间几何计算引擎
        for idx, node in enumerate(self.current_sequence):
            # 跨包调用第一阶段的曼哈顿城市阻抗算法
            segment_distance = GeoCalculator.compute_manhattan_distance(last_node_coord, node["coord"])
            accumulated_dist += segment_distance
            last_node_coord = node["coord"]

            # 建立简单的时效时钟仿真：1单位曼哈顿距离约消耗 1.5 分钟行驶与等待开销
            simulated_time_cost = accumulated_dist * 1.5
            remaining_buffer_time = node["eta_limit"] - simulated_time_cost

            # 灌注渲染至控制台UI表格行
            self.sequence_table.setItem(idx, 0, QTableWidgetItem(f"第 [ {idx + 1} ] 站"))
            self.sequence_table.setItem(idx, 1, QTableWidgetItem(node["order_id"]))

            type_item = QTableWidgetItem("⬇ 取件 (PICK)" if node["type"] == "PICK" else "🏁 送件 (DELIVER)")
            type_item.setForeground(QColor("#3B82F6") if node["type"] == "PICK" else QColor("#10B981"))
            self.sequence_table.setItem(idx, 2, type_item)

            self.sequence_table.setItem(idx, 3, QTableWidgetItem(node["location"]))
            self.sequence_table.setItem(idx, 4, QTableWidgetItem(str(node["coord"])))

            # 时效动态预警渲染
            eta_item = QTableWidgetItem(f"{remaining_buffer_time:.1f} 分钟")
            if remaining_buffer_time < 0:
                eta_item.setText(f"爆单超期 {abs(remaining_buffer_time):.1f} 分钟")
                eta_item.setForeground(QColor("#EF4444"))
                any_node_collapsed = True
            elif remaining_buffer_time <= 8:
                eta_item.setForeground(QColor("#F59E0B"))  # 橙黄色预警
            self.sequence_table.setItem(idx, 5, eta_item)

            # 评估整体时效危急度指标
            risk_factor = int((simulated_time_cost / node["eta_limit"]) * 100)
            if risk_factor > highest_risk_deficit:
                highest_risk_deficit = risk_factor

        # 刷新右翼开销看盘指标
        self.lbl_total_distance.setText(f"{accumulated_dist:.2f} 公里")

        # 风险进度条状态机渲染
        bounded_risk = min(max(highest_risk_deficit, 0), 100)
        self.risk_progress.setValue(bounded_risk)
        if any_node_collapsed:
            self.risk_progress.setStyleSheet("QProgressBar::chunk { background-color: #EF4444; }")
            self.risk_progress.setFormat("时效已爆单 (极度危险)")
        elif bounded_risk > 80:
            self.risk_progress.setStyleSheet("QProgressBar::chunk { background-color: #F59E0B; }")
            self.risk_progress.setFormat("压线送达 (高风险)")
        else:
            self.risk_progress.setStyleSheet("QProgressBar::chunk { background-color: #10B981; }")
            self.risk_progress.setFormat("时效预算安全")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")

    # ==================== 🛠️ 超管人工次序强行干预 ====================
    def action_manual_sequence_shift(self, direction):
        current_row = self.sequence_table.currentRow()
        if current_row < 0:
            QMessageBox.warning(self, "指令拒绝", "未捕捉到有效行焦点，请先在拓扑表格中选中一行行程。")
            return

        target_idx = current_row + direction
        if target_idx < 0 or target_idx >= len(self.current_sequence):
            return  # 边缘溢出拦截

        # 位移互换交换流
        self.current_sequence[current_row], self.current_sequence[target_idx] = \
            self.current_sequence[target_idx], self.current_sequence[current_row]

        self.refresh_rider_context_workflow()
        self.sequence_table.setCurrentCell(target_idx, 0)
        self.push_audit_log("MANUAL", f"人为干预：将节点次序进行了手动位移调换，当前序列已重组。")

    def action_inject_sudden_multi_order(self):
        """
        动态往池中追加具有挑战性的双节点新联单
        """
        if not self.active_rider_id or self.active_rider_id == "RD-903":
            QMessageBox.warning(self, "注入拒绝", "空闲骑手不可直接追加中途联单，请先在订单指派池分配基本运力。")
            return

        new_order_id = f"ORD-{random.randint(700, 799)}"
        pick_node = {"order_id": new_order_id, "type": "PICK", "location": "外卖档口 (突发追加)",
                     "coord": (random.randint(10, 40), random.randint(10, 40)), "eta_limit": 35}
        delv_node = {"order_id": new_order_id, "type": "DELIVER", "location": "高层住宅群 (突发追加)",
                     "coord": (random.randint(10, 40), random.randint(10, 40)), "eta_limit": 55}

        # 默认无序地堆叠在航路最末端
        self.current_sequence.append(pick_node)
        self.current_sequence.append(delv_node)
        self.task_manifest[self.active_rider_id] = list(self.current_sequence)

        self.refresh_rider_context_workflow()
        self.push_audit_log("INJECT",
                            f"流线压力测试：向骑手强行塞入双节点多联单任务锁 [{new_order_id}]，整体时效边界重新收缩！")

    # ==================== 🧠 核心算法层：近似最优求解器 ====================
    def execute_greedy_approximation_solver(self):
        """
        算法实现：自适应最近邻贪心算法 (Nearest Neighbor Approximation)
        核心约束条件：虽然重排次序，但必须遵守“先取件、后送件”的物理先决因果逻辑。
        """
        if len(self.current_sequence) <= 2:
            self.push_audit_log("ALGO", "当前节点密度过低（<=2），无需激活贪心求解器。")
            return

        self.push_audit_log("ALGO",
                            f"启动最近邻空间收敛贪心算法迭代... 当前输入规模: {len(self.current_sequence)} 节点")
        start_time = time.perf_counter()

        unvisited = list(self.current_sequence)
        optimized_result = []

        # 提取初始GPS原点位置
        current_pos = self.rider_gps_anchors[self.active_rider_id]

        # 动态跟踪当前已被取走（已被PICK，但还未DELIVER）的订单容器，用来执行先决条件校验
        picked_orders_pool = set()

        while unvisited:
            best_candidate = None
            minimum_step_dist = float('inf')

            for candidate in unvisited:
                # 【强核心约束过滤防火墙】
                # 如果这个节点是 DELIVER（送件），那么只有当对应的 PICK（取件）节点已经被消化过，才是合法的下一站
                if candidate["type"] == "DELIVER" and candidate["order_id"] not in picked_orders_pool:
                    continue  # 违反因果律，直接跳过此非法解分支

                # 跨包调用空间摩檫力矩阵
                d = GeoCalculator.compute_manhattan_distance(current_pos, candidate["coord"])
                if d < minimum_step_dist:
                    minimum_step_dist = d
                    best_candidate = candidate

            # 如果因为约束条件导致死锁（理论上不可能，做防穿透保护）
            if not best_candidate:
                best_candidate = unvisited[0]

            # 状态更新迁移
            if best_candidate["type"] == "PICK":
                picked_orders_pool.add(best_candidate["order_id"])

            optimized_result.append(best_candidate)
            unvisited.remove(best_candidate)
            current_pos = best_candidate["coord"]

        end_time = time.perf_counter()
        execution_duration = (end_time - start_time) * 1000

        # 更新运行期内存序列并刷新UI
        self.current_sequence = optimized_result
        self.refresh_rider_context_workflow()
        self.push_audit_log("CORE",
                            f"[贪心算法收敛完毕] 耗时: {execution_duration:.3f} ms. 里程开销已完成局部最优化重排！")
        QMessageBox.information(self, "收敛完毕",
                                f"自适应空间几何最近邻解算完成！\n执行耗时: {execution_duration:.3f} 毫秒")

    def execute_brute_force_time_window_solver(self):
        """
        算法实现：严格全排列穷举时间窗全局最优解 (Brute-Force Global Optimum with Precedence Constraints)
        对于多联单较多时进行全局无死角空间爆破，寻找理论上的最短损耗路径。
        """
        nodes_count = len(self.current_sequence)
        if nodes_count > 8:
            QMessageBox.critical(self, "算力熔断保护",
                                 f"当前挂载节点规模为 {nodes_count}，全排列搜索空间达 {math.factorial(nodes_count)}，为防止GUI主线程假死，底层高精度超算算法强制熔断阻断！建议使用贪心近邻算法。")
            return

        if nodes_count <= 2:
            return

        self.push_audit_log("ALGO", "激活超算矩阵：全量可行域空间爆破搜索启动...")
        start_time = time.perf_counter()

        start_gps = self.rider_gps_anchors[self.active_rider_id]
        global_minimum_distance = float('inf')
        theoretical_optimum_sequence = None

        # 暴力枚举全排列
        for permutation in itertools.permutations(self.current_sequence):
            # 1. 快速实施物理因果拓扑合法性检验
            is_valid_topology = True
            picked_tracker = set()

            for node in permutation:
                if node["type"] == "PICK":
                    picked_tracker.add(node["order_id"])
                elif node["type"] == "DELIVER":
                    if node["order_id"] not in picked_tracker:
                        is_valid_topology = False
                        break  # 非法因果路径，直接爆破此叶子节点

            if not is_valid_topology:
                continue

            # 2. 计算该合规路径下的物理累计曼哈顿总阻抗
            current_distance_sum = 0.0
            last_location = start_gps

            for node in permutation:
                current_distance_sum += GeoCalculator.compute_manhattan_distance(last_location, node["coord"])
                last_location = node["coord"]

            # 3. 寻找全域绝对全局收敛最优解
            if current_distance_sum < global_minimum_distance:
                global_minimum_distance = current_distance_sum
                theoretical_optimum_sequence = list(permutation)

        end_time = time.perf_counter()
        elapsed_ms = (end_time - start_time) * 1000

        if theoretical_optimum_sequence:
            self.current_sequence = theoretical_optimum_sequence
            self.refresh_rider_context_workflow()
            self.push_audit_log("CORE",
                                f"[超算爆破成功] 全域可行解空间清扫完毕。耗时: {elapsed_ms:.2f} ms. 已锁定理论航路终极绝对最优解！")
            QMessageBox.information(self, "超算完成",
                                    f"全局精确路径分析器执行完毕！\n全局全排列空间扫描耗时: {elapsed_ms:.2f} 毫秒\n已为您锁定了空间物理开销的绝对极小值点。")


def get_widget(user_info):
    """
    统一热拔插大厅标准的开放接口
    """
    return RouteOptimizationModule(user_info)