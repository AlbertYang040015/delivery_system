import time
import random
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QLabel, QTableWidget, QTableWidgetItem, QTextEdit,
                             QGroupBox, QHeaderView, QMessageBox, QSlider,
                             QLCDNumber, QFrame)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QColor


class HistoryTrackModule(QWidget):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info

        # ==================== 🧠 历史高危追溯骑手轨迹时空帧黑匣子 ====================
        self.target_rider_id = "RIDER-709"
        self.target_rider_name = "张猛 (高阶黄金骑士)"

        # 模拟该骑手在 2026-05-26 12:00 ~ 12:10 核心爆单期被黑匣子捕获的空间时空帧阵列
        self.spatiotemporal_frames = [
            {"tick": 0, "time": "12:00:00", "coord": (15, 20), "payload": 3, "speed": 42,
             "event": "📍 从陆家嘴智能聚合站领单出站，执行并单派送"},
            {"tick": 1, "time": "12:01:00", "coord": (22, 28), "payload": 3, "speed": 45,
             "event": "🟢 航路正常，穿越世纪大道交叉口"},
            {"tick": 2, "time": "12:02:00", "coord": (30, 35), "payload": 3, "speed": 48,
             "event": "🟢 空间几何摩擦力平稳，进入自由巡航段"},
            {"tick": 3, "time": "12:03:00", "coord": (31, 36), "payload": 3, "speed": 2,
             "event": "⚠️ 轨迹异常：遭遇超长红绿灯，空间发生短时静止阻抗"},
            {"tick": 4, "time": "12:04:00", "coord": (32, 35), "payload": 3, "speed": 1,
             "event": "🚨 危机预警：连续2分钟坐标原地滞留！系统疑似发生异常受阻"},
            {"tick": 5, "time": "12:05:00", "coord": (45, 50), "payload": 3, "speed": 55,
             "event": "⚡ 爆发超速：红灯解除，骑手开启极限时效压榨追赶模式"},
            {"tick": 6, "time": "12:06:00", "coord": (58, 62), "payload": 3, "speed": 52,
             "event": "📍 抵达第一个交付锚点：金茂大厦A座，进门登记"},
            {"tick": 7, "time": "12:07:00", "coord": (58, 62), "payload": 2, "speed": 0,
             "event": "📦 成功解构交付1单，手持剩余积压单 2 笔"},
            {"tick": 8, "time": "12:08:00", "coord": (70, 78), "payload": 2, "speed": 46,
             "event": "🟢 开启最后一公里冲刺，切入次干道拓扑网"},
            {"tick": 9, "time": "12:09:00", "coord": (85, 90), "payload": 2, "speed": 40,
             "event": "📍 抵达第二个交付锚点：环球金融中心，正在爬楼"},
            {"tick": 10, "time": "12:10:00", "coord": (85, 90), "payload": 0, "speed": 0,
             "event": "🎉 全量订单高质量履约清仓！全时空闭环链路追溯结束"}
        ]

        self.current_frame_index = 0
        self.is_playing_simulation = False

        self.init_ui()
        self.render_target_spatiotemporal_frame()

    def init_ui(self):
        global_layout = QVBoxLayout(self)
        global_layout.setContentsMargins(15, 15, 15, 15)
        global_layout.setSpacing(12)

        # ==================== 1. 顶部：黑匣子聚焦核心源 ====================
        top_group = QGroupBox("时空数字孪生轨迹回溯目标锁定中枢")
        top_layout = QHBoxLayout(top_group)

        self.lbl_rider_meta = QLabel(f"🎯 追溯骑士：{self.target_rider_id} | {self.target_rider_name}")
        self.lbl_rider_meta.setStyleSheet("font-size: 14px; font-weight: bold; color: #7C3AED;")
        top_layout.addWidget(self.lbl_rider_meta)
        top_layout.addStretch()

        self.lbl_anomaly_summary = QLabel("🧠 AI异常快照：本段历史包含 1 处原地滞留异常风险点")
        self.lbl_anomaly_summary.setStyleSheet("font-weight: bold; color: #F59E0B; font-size: 13px;")
        top_layout.addWidget(self.lbl_anomaly_summary)

        global_layout.addWidget(top_group, 1)

        # ==================== 2. 中部：孪生仿真回演大厅 ====================
        workspace_layout = QHBoxLayout()

        # 【左翼：数字孪生时空切片多维数据监控仪】
        left_box = QGroupBox("目标骑士历史时空切片数字孪生状态透视仪")
        left_vbox = QVBoxLayout(left_box)

        # 动态数字物理仪表盘
        lcd_layout = QHBoxLayout()

        v_lcd_box = QVBoxLayout()
        v_lcd_box.addWidget(QLabel("瞬时测速 (km/h):"))
        self.lcd_speed = QLCDNumber()
        self.lcd_speed.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd_speed.setStyleSheet("color: #10B981; background-color: #111827; min-height: 50px;")
        v_lcd_box.addWidget(self.lcd_speed)
        lcd_layout.addLayout(v_lcd_box)

        v_coord_box = QVBoxLayout()
        v_coord_box.addWidget(QLabel("时空坐标 (X, Y):"))
        self.lbl_coord_display = QLabel("(000, 000)")
        self.lbl_coord_display.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl_coord_display.setStyleSheet(
            "font-family: 'Consolas'; font-size: 24px; font-weight: bold; color: #3B82F6; background-color: #111827; border-radius: 4px; min-height: 50px;")
        v_coord_box.addWidget(self.lbl_coord_display)
        lcd_layout.addLayout(v_coord_box)

        v_load_box = QVBoxLayout()
        v_load_box.addWidget(QLabel("在途携单量 (单):"))
        self.lcd_load = QLCDNumber()
        self.lcd_load.setSegmentStyle(QLCDNumber.SegmentStyle.Flat)
        self.lcd_load.setStyleSheet("color: #F59E0B; background-color: #111827; min-height: 50px;")
        v_load_box.addWidget(self.lcd_load)
        lcd_layout.addLayout(v_load_box)

        left_vbox.addLayout(lcd_layout, 2)

        # 时空切片流水表
        self.track_table = QTableWidget()
        self.track_table.setColumnCount(5)
        self.track_table.setHorizontalHeaderLabels(
            ["时间步长", "历史精确时间", "航路绝对坐标", "实时车速", "孪生履约事件节点"])
        self.track_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.track_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.track_table.itemClicked.connect(self.event_table_row_click_seek)
        left_vbox.addWidget(self.track_table, 8)

        workspace_layout.addWidget(left_box, 7)

        # 【右翼：时空穿梭播放控制器与异常捕获矩阵】
        right_box = QGroupBox("时空穿梭数字控制台")
        right_vbox = QVBoxLayout(right_box)

        # 播放状态控制
        play_group = QGroupBox("数字孪生时空播放控制器")
        play_layout = QVBoxLayout(play_group)

        self.btn_toggle_play = QPushButton("▶ 启动数字孪生全量自动回演")
        self.btn_toggle_play.setStyleSheet("background-color: #059669; color: white; font-weight: bold; padding: 10px;")

        self.btn_step_forward = QPushButton("⏭️ 单步时空向前突进（手动）")
        self.btn_step_backward = QPushButton("⏮️ 单步时空向后倒流（手动）")

        play_layout.addWidget(self.btn_toggle_play)
        play_layout.addWidget(self.btn_step_forward)
        play_layout.addWidget(self.btn_step_backward)
        right_vbox.addWidget(play_group)

        # 时间轴拖拽滑块
        slider_group = QGroupBox("历史时间切片轴微调滑块 (Timeline)")
        slider_layout = QVBoxLayout(slider_group)
        self.timeline_slider = QSlider(Qt.Orientation.Horizontal)
        self.timeline_slider.setRange(0, len(self.spatiotemporal_frames) - 1)
        self.timeline_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        self.timeline_slider.setTickInterval(1)
        self.timeline_slider.valueChanged.connect(self.handler_slider_timeline_seek)
        slider_layout.addWidget(self.timeline_slider)
        right_vbox.addWidget(slider_group)

        # 异常阻抗一键检索
        diagnose_group = QGroupBox("时空黑匣子异常阻抗智能检索")
        diagnose_layout = QVBoxLayout(diagnose_group)
        self.btn_seek_anomaly = QPushButton("🔍 智能检索：直达轨迹高危离散受阻点")
        self.btn_seek_anomaly.setStyleSheet("background-color: #DC2626; color: white; font-weight: bold;")
        diagnose_layout.addWidget(self.btn_seek_anomaly)
        right_vbox.addWidget(diagnose_group)
        right_vbox.addStretch()

        workspace_layout.addWidget(right_box, 3)
        global_layout.addLayout(workspace_layout, 7)

        # ==================== 3. 底部：全数据链路审计追踪日志 ====================
        audit_group = QGroupBox("数字孪生历史重演（HistoryTrack-Kernel）高频时空流式审计日志")
        audit_layout = QVBoxLayout(audit_group)
        self.audit_logger = QTextEdit()
        self.audit_logger.setReadOnly(True)
        audit_layout.addWidget(self.audit_logger)
        global_layout.addWidget(audit_group, 3)

        # ==================== 4. 绑定全量交互动作事件总线 ====================
        self.btn_toggle_play.clicked.connect(self.action_toggle_asynchronous_playback_loop)
        self.btn_step_forward.clicked.connect(lambda: self.adjust_timeline_step(1))
        self.btn_step_backward.clicked.connect(lambda: self.adjust_timeline_step(-1))
        self.btn_seek_anomaly.clicked.connect(self.action_jump_to_anomaly_frame_instantly)

        # 装填静态历史切片表格数据
        self.populate_static_track_table_data()

        # 创建异步时空演进时钟
        self.playback_timer = QTimer(self)
        self.playback_timer.timeout.connect(self.kernel_playback_clock_tick_loop)

        self.push_audit_log("SYS", "历史时空轨迹孪生回溯黑匣子冷启动加载完成。历史快照就绪。")

    # ==================== 🗄️ 基础数据灌注层 ====================
    def populate_static_track_table_data(self):
        self.track_table.setRowCount(len(self.spatiotemporal_frames))
        for idx, frame in enumerate(self.spatiotemporal_frames):
            self.track_table.setItem(idx, 0, QTableWidgetItem(f"Frame-{frame['tick']}"))
            self.track_table.setItem(idx, 1, QTableWidgetItem(frame["time"]))
            self.track_table.setItem(idx, 2, QTableWidgetItem(f"({frame['coord'][0]}, {frame['coord'][1]})"))
            self.track_table.setItem(idx, 3, QTableWidgetItem(f"{frame['speed']} km/h"))

            evt_item = QTableWidgetItem(frame["event"])
            if "🚨" in frame["event"] or "⚠️" in frame["event"]:
                evt_item.setForeground(QColor("#EF4444"))  # 异常高危红
            elif "📍" in frame["event"]:
                evt_item.setForeground(QColor("#3B82F6"))  # 核心节点蓝
            self.track_table.setItem(idx, 4, evt_item)

    # ==================== 🧠 核心数字孪生回演渲染层 ====================
    def render_target_spatiotemporal_frame(self):
        """
        核心渲染管线：提取当前时间切片帧的数据，强力向左翼数字孪生面板和仪表盘进行物理倒灌
        """
        frame = self.spatiotemporal_frames[self.current_frame_index]

        # 1. 倒灌更新三大数字物理仪表盘
        self.lcd_speed.display(frame["speed"])
        self.lcd_load.display(frame["payload"])
        self.lbl_coord_display.setText(f"({frame['coord'][0]:03d}, {frame['coord'][1]:03d})")

        # 2. 同步刷新右侧滑块与左侧表格高亮行指针
        self.timeline_slider.blockSignals(True)
        self.timeline_slider.setValue(self.current_frame_index)
        self.timeline_slider.blockSignals(False)

        self.track_table.selectRow(self.current_frame_index)

        # 3. 溢出流式审计
        self.push_audit_log("TWIN_FLUX",
                            f"孪生重演：切片指针 ➔ Frame-{frame['tick']} | 状态：[车速 {frame['speed']}] [背单 {frame['payload']}] | 日志：{frame['event']}")

    # ==================== 🛠️ 播放控制器时钟控制链 ====================
    def action_toggle_asynchronous_playback_loop(self):
        if self.is_playing_simulation:
            self.playback_timer.stop()
            self.btn_toggle_play.setText("▶ 启动数字孪生全量自动回演")
            self.btn_toggle_play.setStyleSheet(
                "background-color: #059669; color: white; font-weight: bold; padding: 10px;")
            self.is_playing_simulation = False
            self.push_audit_log("CONTROL", "时空穿梭暂停：自动回放挂起。")
        else:
            # 如果已经到结尾，重置回开头
            if self.current_frame_index >= len(self.spatiotemporal_frames) - 1:
                self.current_frame_index = 0
            self.playback_timer.start(1500)  # 每 1.5 秒向前推进一个历史切片帧
            self.btn_toggle_play.setText("⏸️ 暂停数字孪生历史演进")
            self.btn_toggle_play.setStyleSheet(
                "background-color: #F59E0B; color: white; font-weight: bold; padding: 10px;")
            self.is_playing_simulation = True
            self.push_audit_log("CONTROL", "时空穿梭开启：异步时钟切片链自动滚动运行。")
            self.render_target_spatiotemporal_frame()

    def kernel_playback_clock_tick_loop(self):
        if self.current_frame_index < len(self.spatiotemporal_frames) - 1:
            self.current_frame_index += 1
            self.render_target_spatiotemporal_frame()
        else:
            self.playback_timer.stop()
            self.btn_toggle_play.setText("▶ 启动数字孪生全量自动回演")
            self.btn_toggle_play.setStyleSheet(
                "background-color: #059669; color: white; font-weight: bold; padding: 10px;")
            self.is_playing_simulation = False
            self.push_audit_log("CONTROL", "🎉 全量时空帧回演完毕，时空流回归基准稳态。")
            QMessageBox.information(self, "时空追溯结束", f"骑士 {self.target_rider_id} 的历史时空链条已完整重演完毕！")

    def adjust_timeline_step(self, step):
        new_index = self.current_frame_index + step
        if 0 <= new_index < len(self.spatiotemporal_frames):
            self.current_frame_index = new_index
            self.render_target_spatiotemporal_frame()

    def handler_slider_timeline_seek(self, value):
        self.current_frame_index = value
        self.render_target_spatiotemporal_frame()

    def event_table_row_click_seek(self, item):
        self.current_frame_index = item.row()
        self.render_target_spatiotemporal_frame()

    def action_jump_to_anomaly_frame_instantly(self):
        """
        异常瞬时定位：一键将时空指针无视阻抗，精准定位至发生原地滞留红灯警报的 Frame-4
        """
        self.current_frame_index = 4
        self.render_target_spatiotemporal_frame()
        self.push_audit_log("DIAGNOSE", "🚨 特高危阻断跳跃：已强制将数字孪生指针锚定至发生连续滞留的危机切片位置。")
        QMessageBox.warning(self, "异常捕捉成功",
                            "黑匣子已锁定危机切片 (Frame-4)！\n诊断：该时间段发生了连续两分钟的速度归零阻抗，判断为恶劣天气交通受阻或爬楼严重延时。")

    def push_audit_log(self, level, payload):
        timestamp = time.strftime('%H:%M:%S', time.localtime())
        self.audit_logger.append(f"[{timestamp}] [{level}] {payload}")


def get_widget(user_info):
    """
    对接统一分布式热更新大厅标准开放契约
    """
    return HistoryTrackModule(user_info)