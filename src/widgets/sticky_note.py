import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QTextEdit, QMenu, QAction,
                             QColorDialog, QFileDialog, QVBoxLayout, QPushButton, QListWidget, QLineEdit, QHBoxLayout, QListWidgetItem, QSystemTrayIcon, QSizeGrip, QInputDialog, QDialog, QSlider, QLabel)
from PyQt5.QtGui import QColor, QFont, QIcon
from PyQt5.QtCore import Qt, QPoint, QSize

class StickyNote(QWidget):
    def __init__(self, parent=None, color=None):
        super().__init__(parent)
        self.initUI(color)

    def initUI(self, color):
        # 设置窗口基本属性
        self.setWindowTitle('待办事项')
        self.setGeometry(300, 300, 400, 400)  # 位置和大小（调整为更大）
        self.setWindowFlags(
            Qt.FramelessWindowHint |  # 无边框
            Qt.WindowStaysOnTopHint |  # 置顶
            Qt.WindowMinMaxButtonsHint  # 最小化/最大化按钮
        )
        self.setAttribute(Qt.WA_TranslucentBackground)  # 启用透明背景
        
        # 移除setSizeGripEnabled，将在布局中添加QSizeGrip控件来实现拉伸功能

        # 设置默认主题颜色
        default_color = QColor(153, 204, 255, 200)  # 宁静蓝半透明主题
        self.bg_color = color if color else default_color
        
        # 根据背景颜色调整字体颜色
        # 计算背景颜色的亮度
        brightness = (self.bg_color.red() * 299 + self.bg_color.green() * 587 + self.bg_color.blue() * 114) / 1000
        
        # 如果背景较暗，使用白色字体；否则使用黑色字体
        font_color = "white" if brightness < 128 else "black"
        
        # 添加圆角效果和字体颜色
        self.setStyleSheet(f"background-color: rgba{self.bg_color.getRgb()}; border-radius: 15px;")

        # 创建待办事项列表
        self.todo_list = QListWidget()
        self.todo_list.setStyleSheet(f"border: none; padding: 10px; color: {font_color};")
        self.todo_list.setFont(QFont("Times New Roman", 14))
        # 移除滚动条
        self.todo_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.todo_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # 连接双击事件
        self.todo_list.itemDoubleClicked.connect(self.edit_todo_item)
        
        # 创建已完成事项列表
        self.done_list = QListWidget()
        # 连接点击信号，实现点击已选中项取消选中
        self.todo_list.clicked.connect(self.handle_item_click)
        self.done_list.clicked.connect(self.handle_item_click)
        self.done_list.setStyleSheet(f"border: none; padding: 10px; color: {font_color};")
        self.done_list.setFont(QFont("Times New Roman", 14))
        # 移除滚动条
        self.done_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.done_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # 隐藏已完成列表，直到需要显示
        self.done_list.hide()
        
        # 默认显示 Todo 列表
        self.todo_list.show()

        # 创建输入框和按钮
        self.input_field = QLineEdit()
        self.input_field.setFont(QFont("Times New Roman", 14))
        self.input_field.setStyleSheet(f"border: none; padding: 10px; color: {font_color}; background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        self.input_field.hide()  # 默认隐藏输入框
        
        self.add_button = QPushButton()
        self.add_button.setIcon(QIcon('src/resources/add.svg'))
        self.add_button.setIconSize(QSize(24, 24))
        self.add_button.setFont(QFont("Times New Roman", 14))
        self.add_button.setStyleSheet("border: none; padding: 10px; background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        self.add_button.clicked.connect(self.add_todo)
        self.add_button.hide()  # 默认隐藏添加按钮
        
        self.delete_button = QPushButton()
        self.delete_button.setIcon(QIcon('src/resources/delete.svg'))
        self.delete_button.setIconSize(QSize(24, 24))
        self.delete_button.setFont(QFont("Times New Roman", 14))
        self.delete_button.setStyleSheet("border: none; padding: 10px; background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        self.delete_button.clicked.connect(self.delete_todo)
        self.delete_button.hide()  # 默认隐藏删除按钮

        # 创建界面切换按钮
        self.switch_todo_button = QPushButton("Todo")
        self.switch_todo_button.setFont(QFont("Times New Roman", 12))
        self.switch_todo_button.setStyleSheet("border: none; padding: 10px; background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        self.switch_todo_button.clicked.connect(self.show_todo_interface)
        self.switch_todo_button.hide()  # 默认隐藏界面切换按钮
        
        self.switch_done_button = QPushButton("Done")
        self.switch_done_button.setFont(QFont("Times New Roman", 12))
        self.switch_done_button.setStyleSheet("border: none; padding: 10px; background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        self.switch_done_button.clicked.connect(self.show_done_interface)
        self.switch_done_button.hide()  # 默认隐藏界面切换按钮
        
        # 创建一个包含切换按钮的水平布局
        switch_layout = QHBoxLayout()
        switch_layout.addWidget(self.switch_todo_button)
        switch_layout.addWidget(self.switch_done_button)
        switch_layout.addStretch()
        
        # 布局管理
        layout = QVBoxLayout()
        layout.addLayout(switch_layout)
        layout.addWidget(self.todo_list)
        layout.addWidget(self.done_list)
        
        # 创建一个包含输入框和按钮的水平布局
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.add_button)
        input_layout.addWidget(self.delete_button)
        
        # 添加 QSizeGrip 控件以实现窗口拉伸
        size_grip = QSizeGrip(self)
        size_grip.setStyleSheet("background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        # 创建一个包含输入布局和大小调整控件的底部布局
        bottom_layout = QHBoxLayout()
        bottom_layout.addLayout(input_layout)
        bottom_layout.addWidget(size_grip, 0, Qt.AlignBottom | Qt.AlignRight)
        
        layout.addLayout(bottom_layout)
        
        layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(layout)

        # 拖动相关变量
        self.dragging = False
        self.drag_position = QPoint()
        
        # 编辑模式状态变量
        self.edit_mode = False
        # 当前编辑的项目
        self.current_editing_item = None
        
        # 保存size_grip的引用以便控制其可见性
        self.size_grip = size_grip
        # 在非编辑模式下隐藏size_grip
        self.size_grip.hide()

        # 显示窗口
        self.show()

    def contextMenuEvent(self, event):
        """创建右键菜单"""
        menu = QMenu(self)
        
        # 设置菜单样式
        menu.setStyleSheet("""
            QMenu {
                background-color: #f8f8f8;
                border: 1px solid #ccc;
                border-radius: 8px;
                padding: 5px;
                font-size: 18px;  /* 设置字体大小为18px */
            }
            QMenu::item {
                padding: 6px 20px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #4d90fe;
                color: white;
            }
            QMenu::separator {
                height: 1px;
                background: #ddd;
                margin: 5px 0px;
            }
            QMenu::indicator {
                width: 13px;
                height: 13px;
            }
        """)
        
        # 预设主题菜单
        theme_menu = menu.addMenu("预设主题")
        
        # 不透明主题
        opaque_menu = theme_menu.addMenu("不透明主题")
        
        # 定义不透明主题
        themes_opaque = {
            "清新薄荷": QColor(153, 255, 204, 255),
            "温暖橙色": QColor(255, 204, 153, 255),
            "宁静蓝": QColor(153, 204, 255, 255),
            "浪漫紫": QColor(204, 153, 255, 255),
            "优雅灰": QColor(204, 204, 204, 255),
            "活力红": QColor(255, 102, 102, 255),
            "阳光黄": QColor(255, 255, 102, 255),
            "森林绿": QColor(102, 204, 102, 255),
            "天空蓝": QColor(102, 204, 255, 255),
            "星空灰": QColor(51, 51, 51, 255)
        }
        
        for name, color in themes_opaque.items():
            action = QAction(name, self)
            action.triggered.connect(lambda checked, c=color: self.change_theme(c))
            opaque_menu.addAction(action)
        
        # 半透明主题
        semi_transparent_menu = theme_menu.addMenu("半透明主题")
        
        # 定义半透明主题
        themes_semi = {
            "清新薄荷": QColor(153, 255, 204, 200),
            "温暖橙色": QColor(255, 204, 153, 200),
            "宁静蓝": QColor(153, 204, 255, 200),
            "浪漫紫": QColor(204, 153, 255, 200),
            "优雅灰": QColor(204, 204, 204, 200),
            "活力红": QColor(255, 102, 102, 200),
            "阳光黄": QColor(255, 255, 102, 200),
            "森林绿": QColor(102, 204, 102, 200),
            "天空蓝": QColor(102, 204, 255, 200),
            "星空灰": QColor(51, 51, 51, 200)
        }
        
        for name, color in themes_semi.items():
            action = QAction(name, self)
            action.triggered.connect(lambda checked, c=color: self.change_theme(c))
            semi_transparent_menu.addAction(action)
        
        # 透明主题
        transparent_menu = theme_menu.addMenu("透明主题")
        
        # 定义透明主题
        themes_transparent = {
            "清新薄荷": QColor(153, 255, 204, 150),
            "温暖橙色": QColor(255, 204, 153, 150),
            "宁静蓝": QColor(153, 204, 255, 150),
            "浪漫紫": QColor(204, 153, 255, 150),
            "优雅灰": QColor(204, 204, 204, 150),
            "活力红": QColor(255, 102, 102, 150),
            "阳光黄": QColor(255, 255, 102, 150),
            "森林绿": QColor(102, 204, 102, 150),
            "天空蓝": QColor(102, 204, 255, 150),
            "星空灰": QColor(51, 51, 51, 150)
        }
        
        for name, color in themes_transparent.items():
            action = QAction(name, self)
            action.triggered.connect(lambda checked, c=color: self.change_theme(c))
            transparent_menu.addAction(action)
        
        # 移除背景透明度菜单
        # transparency_menu = menu.addMenu("背景透明度")
        # 
        # opaque_action = QAction("不透明", self)
        # opaque_action.triggered.connect(lambda: self.change_transparency(255))
        # transparency_menu.addAction(opaque_action)
        # 
        # semi_transparent_action = QAction("半透明", self)
        # semi_transparent_action.triggered.connect(lambda: self.change_transparency(200))
        # transparency_menu.addAction(semi_transparent_action)
        # 
        # transparent_action = QAction("透明", self)
        # transparent_action.triggered.connect(lambda: self.change_transparency(150))
        # transparency_menu.addAction(transparent_action)
        # 
        # # 移除自定义透明度选项
        # # custom_transparency_action = QAction("自定义透明度", self)
        # # custom_transparency_action.triggered.connect(self.choose_custom_transparency)
        # # transparency_menu.addAction(custom_transparency_action)
        
        # 添加分隔符
        menu.addSeparator()
        
        # 编辑功能开关
        edit_menu = menu.addMenu("编辑功能")
        
        show_edit_action = QAction("启动编辑", self)
        show_edit_action.triggered.connect(self.show_edit_controls)
        edit_menu.addAction(show_edit_action)
        
        hide_edit_action = QAction("关闭编辑", self)
        hide_edit_action.triggered.connect(self.hide_edit_controls)
        edit_menu.addAction(hide_edit_action)
        
        # 在编辑模式下且有待办事项被选中时，添加移动到 Done 列表的选项
        if self.edit_mode and self.todo_list.currentItem():
            move_to_done_action = QAction("移动到 Done", self)
            move_to_done_action.triggered.connect(self.move_to_done)
            edit_menu.addAction(move_to_done_action)
        
        # 在编辑模式下且有已完成事项被选中时，添加从 Done 列表移回 Todo 的选项
        if self.edit_mode and self.done_list.currentItem():
            move_to_todo_action = QAction("移回 Todo", self)
            move_to_todo_action.triggered.connect(self.move_to_todo)
            edit_menu.addAction(move_to_todo_action)
        
        # 添加分隔符
        menu.addSeparator()
        
        # 字体设置
        font_menu = menu.addMenu("字体")
        
        # 字体样式子菜单
        font_style_menu = font_menu.addMenu("样式")
        font_style_menu.setTearOffEnabled(True)  # 允许菜单撕下查看
        
        # 字体样式子菜单
        from PyQt5.QtGui import QFontDatabase
        db = QFontDatabase()
        font_styles = db.families()
        
        for font_name in font_styles:
            font_action = QAction(font_name, self)
            font_action.triggered.connect(lambda checked, f=font_name: self.set_font_style(f))
            font_style_menu.addAction(font_action)
        
        # 字体大小子菜单
        font_size_menu = font_menu.addMenu("大小")
        
        font_small_action = QAction("小", self)
        font_small_action.triggered.connect(lambda: self.set_font_size_point(10))
        font_size_menu.addAction(font_small_action)
        
        font_medium_action = QAction("中", self)
        font_medium_action.triggered.connect(lambda: self.set_font_size_point(12))
        font_size_menu.addAction(font_medium_action)
        
        font_large_action = QAction("大", self)
        font_large_action.triggered.connect(lambda: self.set_font_size_point(14))
        font_size_menu.addAction(font_large_action)
        
        font_xlarge_action = QAction("超大", self)
        font_xlarge_action.triggered.connect(lambda: self.set_font_size_point(16))
        font_size_menu.addAction(font_xlarge_action)
        
        # 添加分隔符
        menu.addSeparator()
        
        # 其他功能
        save_action = QAction("保存", self)
        save_action.triggered.connect(self.save_note)
        menu.addAction(save_action)
        
        open_action = QAction("打开", self)
        open_action.triggered.connect(self.open_note)
        menu.addAction(open_action)
        
        # 添加分隔符
        menu.addSeparator()
        
        # 在编辑模式下且有待办事项被选中时，添加移动到 Done 列表的选项
        if self.edit_mode and self.todo_list.currentItem():
            move_to_done_action = QAction("移动到 Done", self)
            move_to_done_action.triggered.connect(self.move_to_done)
            menu.addAction(move_to_done_action)
        
        # 在编辑模式下且有已完成事项被选中时，添加从 Done 列表移回 Todo 的选项
        if self.edit_mode and self.done_list.currentItem():
            move_to_todo_action = QAction("移回 Todo", self)
            move_to_todo_action.triggered.connect(self.move_to_todo)
            menu.addAction(move_to_todo_action)
        
        # 添加分隔符
        menu.addSeparator()
        
        close_action = QAction("隐藏", self)
        close_action.triggered.connect(self.hide)
        menu.addAction(close_action)
        
        menu.exec_(event.globalPos())

    def show_edit_controls(self):
        """显示编辑控件"""
        self.input_field.show()
        self.add_button.show()
        self.delete_button.show()
        self.size_grip.show()
        self.switch_todo_button.show()
        self.switch_done_button.show()
        self.edit_mode = True

    def hide_edit_controls(self):
        """隐藏编辑控件"""
        self.input_field.hide()
        self.add_button.hide()
        self.delete_button.hide()
        self.size_grip.hide()
        self.switch_todo_button.hide()
        self.switch_done_button.hide()
        self.edit_mode = False
        # 取消任何选中状态
        self.todo_list.clearSelection()
        
    def edit_todo_item(self, item):
        """双击编辑便签项"""
        if self.edit_mode:
            # 在编辑模式下，双击项目进入编辑状态
            # 将内容放到输入框中继续编辑
            self.input_field.setText(item.text())
            # 保存当前编辑项的引用，以便后续更新
            self.current_editing_item = item

    def handle_item_click(self, index):
        """点击列表项时，如果点击的是当前选中项，则取消选中"""
        sender = self.sender()
        item = sender.itemFromIndex(index)
        
        if sender.currentItem() == item:
            # 点击的是当前选中项 → 取消选中
            sender.clearSelection()
            sender.setCurrentItem(None)

    def mousePressEvent(self, event):
        """鼠标按下事件，用于拖动窗口和取消选中状态"""
        if event.button() == Qt.LeftButton:
            # 获取点击位置相对于窗口的坐标
            local_pos = event.pos()
            
            # 检查点击是否在输入框、按钮等编辑控件上
            clicked_on_input = self.input_field.geometry().contains(local_pos)
            clicked_on_add = self.add_button.geometry().contains(local_pos)
            clicked_on_delete = self.delete_button.geometry().contains(local_pos)
            
            # 检查点击是否在todo_list或done_list内部
            clicked_on_todo = self.todo_list.geometry().contains(local_pos)
            clicked_on_done = self.done_list.geometry().contains(local_pos)
            
            # 获取列表中被点击的项
            item_in_todo = self.todo_list.itemAt(local_pos) if clicked_on_todo else None
            item_in_done = self.done_list.itemAt(local_pos) if clicked_on_done else None
            
            # 如果点击在列表项上，则不执行拖动
            if item_in_todo is not None or item_in_done is not None:
                # 如果点击的是列表项，则调用父类的mousePressEvent来处理选中等逻辑
                super().mousePressEvent(event)
                return

            # 如果在编辑模式下，并且点击在编辑控件上，则不执行拖动
            if self.edit_mode and (clicked_on_input or clicked_on_add or clicked_on_delete):
                # 点击在编辑控件上，不处理拖动，让控件自己处理事件
                super().mousePressEvent(event)
                return
            
            # 如果点击在列表的空白区域（列表可见但点击处无item），取消选中并允许拖动
            if (clicked_on_todo and item_in_todo is None) or (clicked_on_done and item_in_done is None):
                if clicked_on_todo:
                    self.todo_list.clearSelection()
                    self.todo_list.setCurrentItem(None)
                if clicked_on_done:
                    self.done_list.clearSelection()
                    self.done_list.setCurrentItem(None)
                # 执行拖动
                self.dragging = True
                self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
                event.accept()
                return
            
            # 如果点击在窗口主体（非列表区域，非编辑控件区域），则执行拖动
            # 这包括了非编辑模式下的大部分区域，以及编辑模式下列表和编辑控件之外的区域
            if not clicked_on_todo and not clicked_on_done:
                # 如果在非编辑模式下，或者在编辑模式下但点击不在编辑控件上
                if not self.edit_mode or not (clicked_on_input or clicked_on_add or clicked_on_delete):
                    # 取消所有选中状态
                    self.todo_list.clearSelection()
                    self.todo_list.setCurrentItem(None)
                    self.done_list.clearSelection()
                    self.done_list.setCurrentItem(None)
                    # 执行拖动
                    self.dragging = True
                    self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
                    event.accept()
                    return
        
        # 处理其他鼠标按键或未被上述条件捕获的事件
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """鼠标移动事件，用于拖动窗口"""
        if self.dragging and event.buttons() & Qt.LeftButton:
            # 处理窗口拖动
            self.move(event.globalPos() - self.drag_position)
            event.accept()
        else:
            super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        """鼠标释放事件，结束拖动"""
        self.dragging = False
        super().mouseReleaseEvent(event)

    def change_theme(self, color):
        """切换主题颜色"""
        # 更新主题颜色
        self.theme_color = color
        
        # 根据背景颜色设置不同的字体颜色
        # 使用HSV色彩空间来决定字体颜色，以获得更好的视觉效果
        hue = color.hue()
        saturation = color.saturation()
        value = color.value()
        
        # 根据背景颜色的色调选择互补色作为字体颜色
        if saturation > 50:  # 饱和度较高的颜色
            # 使用互补色
            complementary_hue = (hue + 180) % 360
            font_color = QColor.fromHsv(complementary_hue, 255, 255)
        else:  # 饱和度较低或灰色系
            # 根据亮度选择黑白灰
            if value > 180:  # 很亮的颜色
                font_color = QColor(51, 51, 51)  # 深灰
            elif value < 75:  # 很暗的颜色
                font_color = QColor(255, 255, 255)  # 白色
            else:  # 中等亮度
                if value > 127:
                    font_color = QColor(0, 0, 0)  # 黑色
                else:
                    font_color = QColor(255, 255, 255)  # 白色
        
        # 应用样式表
        self.setStyleSheet(f"""
            QWidget {{
                background-color: rgba({color.red()}, {color.green()}, {color.blue()}, {color.alpha()});
                border-radius: 10px;
            }}
        """)
        
        # 更新列表和输入框的样式
        self.todo_list.setStyleSheet(f"border: none; padding: 10px; color: {font_color.name()};")
        self.done_list.setStyleSheet(f"border: none; padding: 10px; color: {font_color.name()};")
        self.input_field.setStyleSheet(f"border: none; padding: 10px; color: {font_color.name()}; background-color: rgba(255, 255, 255, 30); border-radius: 5px;")
        
        # 更新按钮样式
        button_style = f"border: none; padding: 10px; color: {font_color.name()}; background-color: rgba(255, 255, 255, 30); border-radius: 5px;"
        self.add_button.setStyleSheet(button_style)
        self.delete_button.setStyleSheet(button_style)
        self.switch_todo_button.setStyleSheet(button_style)
        self.switch_done_button.setStyleSheet(button_style)

    def change_color(self, color):
        """改变便签颜色（保留以保持向后兼容）"""
        self.change_theme(color)

    def choose_custom_color(self):
        """选择自定义颜色（已移除功能）"""
        pass

    def new_note(self):
        """新建一个便签"""
        StickyNote(self.parent())

    def save_note(self):
        """保存便签内容"""
        # 保存待办事项列表内容
        items = []
        for i in range(self.todo_list.count()):
            items.append(self.todo_list.item(i).text())
        content = "\n".join(items)
        
        file_path, _ = QFileDialog.getSaveFileName(
            self, "保存便签", os.path.expanduser("~"), "文本文件 (*.txt)"
        )

        if file_path:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)

    def open_note(self):
        """打开便签文件"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "打开便签", os.path.expanduser("~"), "文本文件 (*.txt)"
        )

        if file_path:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # 清空当前列表并添加新项目
                self.todo_list.clear()
                for line in content.splitlines():
                    if line.strip():  # 忽略空行
                        self.todo_list.addItem(line.strip())

    def add_todo(self):
        """添加待办事项"""
        text = self.input_field.text()
        if text:
            # 如果有正在编辑的项目，则更新它而不是添加新项目
            if self.current_editing_item:
                self.current_editing_item.setText(text)
                self.current_editing_item = None
            else:
                # 添加序号
                count = self.todo_list.count() + 1
                self.todo_list.addItem(f"{count}. {text}")
            self.input_field.clear()

    def delete_todo(self):
        """删除选中的待办事项"""
        current_item = self.todo_list.currentItem()
        if current_item:
            self.todo_list.takeItem(self.todo_list.row(current_item))
            # 重新排序待办列表
            self.reorder_todo_list()
        # 清除选择状态
        self.todo_list.clearSelection()
        self.todo_list.setCurrentItem(None)

    def change_transparency(self, alpha):
        """改变背景透明度"""
        self.bg_color.setAlpha(alpha)
        self.setStyleSheet(f"background-color: rgba{self.bg_color.getRgb()}; border-radius: 15px;")

    def choose_custom_transparency(self):
        """选择自定义透明度"""
        # 创建一个简单的对话框来输入透明度值
        dialog = QDialog(self)
        dialog.setWindowTitle("设置透明度")
        dialog.setFixedSize(300, 100)
        
        layout = QVBoxLayout()
        
        label = QLabel("调整透明度 (0-255):")
        layout.addWidget(label)
        
        slider = QSlider(Qt.Horizontal)
        slider.setMinimum(0)
        slider.setMaximum(255)
        slider.setValue(self.bg_color.alpha())
        slider.valueChanged.connect(lambda value: self.change_transparency(value))
        layout.addWidget(slider)
        
        dialog.setLayout(layout)
        dialog.exec_()

    def set_font_style(self, font_name):
        """设置字体样式"""
        # 设置待办事项列表的字体样式
        font = self.todo_list.font()
        font.setFamily(font_name)
        self.todo_list.setFont(font)
        
        # 设置已完成事项列表的字体样式
        font = self.done_list.font()
        font.setFamily(font_name)
        self.done_list.setFont(font)
        
        # 设置输入框的字体样式
        font = self.input_field.font()
        font.setFamily(font_name)
        self.input_field.setFont(font)
        
        # 设置按钮的字体样式
        font = self.add_button.font()
        font.setFamily(font_name)
        self.add_button.setFont(font)
        
        font = self.delete_button.font()
        font.setFamily(font_name)
        self.delete_button.setFont(font)
        
        font = self.switch_todo_button.font()
        font.setFamily(font_name)
        self.switch_todo_button.setFont(font)
        
        font = self.switch_done_button.font()
        font.setFamily(font_name)
        self.switch_done_button.setFont(font)
        
    def set_font_size_point(self, size):
        """设置字体大小"""
        # 设置待办事项列表的字体大小
        font = self.todo_list.font()
        font.setPointSize(size)
        self.todo_list.setFont(font)
        
        # 设置已完成事项列表的字体大小
        font = self.done_list.font()
        font.setPointSize(size)
        self.done_list.setFont(font)
        
        # 设置输入框的字体大小
        font = self.input_field.font()
        font.setPointSize(size)
        self.input_field.setFont(font)
        
        # 设置按钮的字体大小
        font = self.add_button.font()
        font.setPointSize(size)
        self.add_button.setFont(font)
        
        font = self.delete_button.font()
        font.setPointSize(size)
        self.delete_button.setFont(font)
        
        font = self.switch_todo_button.font()
        font.setPointSize(size)
        self.switch_todo_button.setFont(font)
        
        font = self.switch_done_button.font()
        font.setPointSize(size)
        self.switch_done_button.setFont(font)
        
    def set_font_color(self, color):
        """设置字体颜色（已移除功能）"""
        pass

    def choose_custom_font_color(self):
        """选择自定义字体颜色（已移除功能）"""
        pass
            
    def closeEvent(self, event):
        """重写关闭事件，使窗口关闭时最小化到系统托盘"""
        event.ignore()
        self.hide()
        
    def move_to_done(self):
        """将选中的待办事项移动到已完成列表"""
        current_item = self.todo_list.currentItem()
        if current_item:
            # 获取原始文本（去掉序号）
            original_text = current_item.text().split('. ', 1)[1] if '. ' in current_item.text() else current_item.text()
            # 从待办列表中移除
            self.todo_list.takeItem(self.todo_list.row(current_item))
            # 添加到已完成列表，添加新的序号
            count = self.done_list.count() + 1
            self.done_list.addItem(f"{count}. {original_text}")
            # 重新排序待办列表
        self.reorder_todo_list()
        # 清除选择状态
        self.todo_list.clearSelection()
        self.todo_list.setCurrentItem(None)
            
    def move_to_todo(self):
        """将选中的已完成事项移动回待办列表"""
        current_item = self.done_list.currentItem()
        if current_item:
            # 获取原始文本（去掉序号）
            original_text = current_item.text().split('. ', 1)[1] if '. ' in current_item.text() else current_item.text()
            # 从已完成列表中移除
            self.done_list.takeItem(self.done_list.row(current_item))
            # 添加到待办列表，添加新的序号
            count = self.todo_list.count() + 1
            self.todo_list.addItem(f"{count}. {original_text}")
            # 重新排序已完成列表
            self.reorder_done_list()
        # 清除选择状态
        self.done_list.clearSelection()
        self.done_list.setCurrentItem(None)
            
    def show_todo_interface(self):
        """显示待办事项界面"""
        self.todo_list.show()
        self.done_list.hide()
        # 更新按钮样式，保持padding一致
        self.switch_todo_button.setStyleSheet("background-color: rgba(255, 255, 255, 100); border-radius: 5px; padding: 10px;")
        self.switch_done_button.setStyleSheet("background-color: rgba(255, 255, 255, 30); border-radius: 5px; padding: 10px;")
        
    def show_done_interface(self):
        """显示已完成事项界面"""
        self.todo_list.hide()
        self.done_list.show()
        # 更新按钮样式，保持padding一致
        self.switch_done_button.setStyleSheet("background-color: rgba(255, 255, 255, 100); border-radius: 5px; padding: 10px;")
        self.switch_todo_button.setStyleSheet("background-color: rgba(255, 255, 255, 30); border-radius: 5px; padding: 10px;")
            
    def reorder_todo_list(self):
        """重新排序待办列表"""
        for i in range(self.todo_list.count()):
            item = self.todo_list.item(i)
            # 获取原始文本（去掉序号）
            original_text = item.text().split('. ', 1)[1] if '. ' in item.text() else item.text()
            # 添加新的序号
            item.setText(f"{i+1}. {original_text}")
            
    def reorder_done_list(self):
        """重新排序已完成列表"""
        for i in range(self.done_list.count()):
            item = self.done_list.item(i)
            # 获取原始文本（去掉序号）
            original_text = item.text().split('. ', 1)[1] if '. ' in item.text() else item.text()
            # 添加新的序号
            item.setText(f"{i+1}. {original_text}")