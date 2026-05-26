class ThemeStyles:
    DARK_CONSOLE_QSS = """
        /* 全局主窗体底色 */
        QMainWindow {
            background-color: #0B0F19;
        }

        /* 侧边栏列表导航控键 */
        QListWidget {
            background-color: #111827;
            border: 1px solid #1F2937;
            border-radius: 8px;
            color: #9CA3AF;
            padding: 5px;
            font-size: 14px;
        }
        QListWidget::item {
            padding: 14px 12px;
            border-radius: 6px;
            margin-bottom: 6px;
            color: #A0AEC0;
        }
        QListWidget::item:hover {
            background-color: #1F2937;
            color: #F3F4F6;
        }
        QListWidget::item:selected {
            background-color: #2563EB;
            color: #FFFFFF;
            font-weight: bold;
        }

        /* 面板容器与群组框 */
        QGroupBox {
            border: 1px solid #1F2937;
            border-radius: 8px;
            margin-top: 15px;
            font-weight: bold;
            font-size: 14px;
            color: #F3F4F6;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 15px;
            padding: 0 5px;
            color: #3B82F6;
        }

        /* 高级表格数据视图 */
        QTableWidget {
            background-color: #111827;
            border: 1px solid #1F2937;
            gridline-color: #1F2937;
            color: #E5E7EB;
            font-size: 13px;
            selection-background-color: #1E3A8A;
            selection-color: #3B82F6;
            border-radius: 6px;
        }
        QTableWidget::item {
            padding: 8px;
        }
        QHeaderView::section {
            background-color: #1F2937;
            color: #9CA3AF;
            padding: 8px;
            border: none;
            font-weight: bold;
            font-size: 13px;
            border-bottom: 1px solid #374151;
        }

        /* 输入框与微调器 */
        QLineEdit, QSpinBox, QDoubleSpinBox, QComboBox {
            background-color: #1F2937;
            border: 1px solid #374151;
            border-radius: 6px;
            padding: 8px;
            color: #FFFFFF;
            font-size: 13px;
        }
        QLineEdit:focus, QSpinBox:focus, QComboBox:focus {
            border: 1px solid #3B82F6;
            background-color: #111827;
        }

        /* 日志流文本审计器 */
        QTextEdit {
            background-color: #030712;
            border: 1px solid #1F2937;
            border-radius: 6px;
            color: #10B981;
            font-family: "Consolas", "Courier New", monospace;
            font-size: 13px;
            padding: 10px;
        }

        /* 滑块调节面板 */
        QSlider::groove:horizontal {
            border: 1px solid #374151;
            height: 6px;
            background: #1F2937;
            border-radius: 3px;
        }
        QSlider::handle:horizontal {
            background: #3B82F6;
            border: 1px solid #2563EB;
            width: 14px;
            margin: -4px 0;
            border-radius: 7px;
        }
        QSlider::handle:horizontal:hover {
            background: #60A5FA;
        }

        /* 滚动条美化 */
        QScrollBar:vertical {
            background: #111827;
            width: 8px;
            margin: 0px;
        }
        QScrollBar::handle:vertical {
            background: #374151;
            min-height: 20px;
            border-radius: 4px;
        }
        QScrollBar::handle:vertical:hover {
            background: #4B5563;
        }
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            background: none;
        }
    """