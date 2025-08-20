import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QTextEdit, QMenu, QAction,
                             QColorDialog, QFileDialog, QVBoxLayout, QPushButton, QListWidget, QLineEdit, QHBoxLayout, QListWidgetItem, QSystemTrayIcon, QSizeGrip, QInputDialog)
from PyQt5.QtGui import QColor, QFont, QIcon
from PyQt5.QtCore import Qt, QPoint, QSize

class StickyNote(QWidget):
    def __init__(self, parent=None, color=None):
        super().__init__(parent)
        self.initUI(color)

    def initUI(self, color):
        # 设置窗口基本属性
        self.setWindowTitle('待办事项')
        self.setGeometry(300, 300, 400, 300)  # 位置和大小（调整为更大）
        self.setWindowFlags(
            Qt.FramelessWindowHint |  # 无边框
            Qt.WindowStaysOnTopHint |  # 置顶
            Qt.WindowMinMaxButtonsHint  # 最小化/最大化按钮
        )
        self.setAttribute(Qt.WA_TranslucentBackground)  # 启用透明背景
        
        # 移除setSizeGripEnabled，将在布局中添加QSizeGrip控件来实现拉伸功能

        # 设置默认颜色
        default_color = QColor(100, 100, 100, 200)  # 偏黑色的灰色半透明
        self.bg_color = color if color else default_color
        # 添加圆角效果
        self.setStyleSheet(f"background-color: rgba{self.bg_color.getRgb()}; border-radius: 15px;")

        # 创建待办事项列表
        self.todo_list = QListWidget()
        self.todo_list.setStyleSheet("border: none; padding: 10px;")
        self.todo_list.setFont(QFont("SimHei", 12))
        # 移除滚动条
        self.todo_list.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.todo_list.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        # 连接双击事件
        self.todo_list.itemDoubleClicked.connect(self.edit_todo_item)

        # 创建输入框和按钮
        self.input_field = QLineEdit()
        self.input_field.setFont(QFont("SimHei", 12))
        self.input_field.setStyleSheet("padding: 5px;")
        
        self.add_button = QPushButton()
        self.add_button.setIcon(QIcon('add.svg'))
        self.add_button.setIconSize(QSize(24, 24))
        self.add_button.clicked.connect(self.add_todo)
        
        self.delete_button = QPushButton()
        self.delete_button.setIcon(QIcon('delete.svg'))
        self.delete_button.setIconSize(QSize(24, 24))
        self.delete_button.clicked.connect(self.delete_todo)

        # 布局管理
        layout = QVBoxLayout()
        layout.addWidget(self.todo_list)
        
        # 创建一个包含输入框和按钮的水平布局
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.input_field)
        input_layout.addWidget(self.add_button)
        input_layout.addWidget(self.delete_button)
        
        # 添加 QSizeGrip 控件以实现窗口拉伸
        from PyQt5.QtWidgets import QSizeGrip
        size_grip = QSizeGrip(self)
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

        # 显示窗口
        self.show()

    def contextMenuEvent(self, event):
        """创建右键菜单"""
        menu = QMenu(self)
        
        # 颜色子菜单
        color_menu = menu.addMenu("更换颜色")
        
        yellow_action = QAction("黄色", self)
        yellow_action.triggered.connect(lambda: self.change_color(QColor(255, 255, 153)))
        color_menu.addAction(yellow_action)
        
        green_action = QAction("绿色", self)
        green_action.triggered.connect(lambda: self.change_color(QColor(153, 255, 153)))
        color_menu.addAction(green_action)
        
        blue_action = QAction("蓝色", self)
        blue_action.triggered.connect(lambda: self.change_color(QColor(153, 255, 255)))
        color_menu.addAction(blue_action)
        
        pink_action = QAction("粉色", self)
        pink_action.triggered.connect(lambda: self.change_color(QColor(255, 153, 255)))
        color_menu.addAction(pink_action)
        
        # 添加自定义颜色选项
        custom_color_action = QAction("自定义颜色", self)
        custom_color_action.triggered.connect(self.choose_custom_color)
        color_menu.addAction(custom_color_action)
        
        # 添加分隔符
        menu.addSeparator()
        
        # 背景透明度菜单
        transparency_menu = menu.addMenu("背景透明度")
        
        opaque_action = QAction("不透明", self)
        opaque_action.triggered.connect(lambda: self.change_transparency(255))
        transparency_menu.addAction(opaque_action)
        
        semi_transparent_action = QAction("半透明", self)
        semi_transparent_action.triggered.connect(lambda: self.change_transparency(200))
        transparency_menu.addAction(semi_transparent_action)
        
        transparent_action = QAction("透明", self)
        transparent_action.triggered.connect(lambda: self.change_transparency(150))
        transparency_menu.addAction(transparent_action)
        
        # 添加自定义透明度选项
        custom_transparency_action = QAction("自定义透明度", self)
        custom_transparency_action.triggered.connect(self.choose_custom_transparency)
        transparency_menu.addAction(custom_transparency_action)
        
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
        
        # 添加分隔符
        menu.addSeparator()
        
        # 字体设置
        font_menu = menu.addMenu("字体")
        
        # 字体大小子菜单
        font_size_menu = font_menu.addMenu("大小")
        
        font_small_action = QAction("小", self)
        font_small_action.triggered.connect(lambda: self.set_font_size(10))
        font_size_menu.addAction(font_small_action)
        
        font_medium_action = QAction("中", self)
        font_medium_action.triggered.connect(lambda: self.set_font_size(12))
        font_size_menu.addAction(font_medium_action)
        
        font_large_action = QAction("大", self)
        font_large_action.triggered.connect(lambda: self.set_font_size(14))
        font_size_menu.addAction(font_large_action)
        
        font_xlarge_action = QAction("超大", self)
        font_xlarge_action.triggered.connect(lambda: self.set_font_size(16))
        font_size_menu.addAction(font_xlarge_action)
        
        # 字体颜色子菜单
        font_color_menu = font_menu.addMenu("颜色")
        
        font_black_action = QAction("黑色", self)
        font_black_action.triggered.connect(lambda: self.set_font_color(QColor(0, 0, 0)))
        font_color_menu.addAction(font_black_action)
        
        font_red_action = QAction("红色", self)
        font_red_action.triggered.connect(lambda: self.set_font_color(QColor(255, 0, 0)))
        font_color_menu.addAction(font_red_action)
        
        font_green_action = QAction("绿色", self)
        font_green_action.triggered.connect(lambda: self.set_font_color(QColor(0, 255, 0)))
        font_color_menu.addAction(font_green_action)
        
        font_blue_action = QAction("蓝色", self)
        font_blue_action.triggered.connect(lambda: self.set_font_color(QColor(0, 0, 255)))
        font_color_menu.addAction(font_blue_action)
        
        # 添加自定义颜色选项
        font_custom_color_action = QAction("自定义颜色", self)
        font_custom_color_action.triggered.connect(self.choose_custom_font_color)
        font_color_menu.addAction(font_custom_color_action)
        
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
        
        close_action = QAction("关闭", self)
        close_action.triggered.connect(self.hide)
        menu.addAction(close_action)
        
        menu.exec_(event.globalPos())

    def show_edit_controls(self):
        """显示编辑控件"""
        self.input_field.show()
        self.add_button.show()
        self.delete_button.show()
        self.size_grip.show()
        self.edit_mode = True

    def hide_edit_controls(self):
        """隐藏编辑控件"""
        self.input_field.hide()
        self.add_button.hide()
        self.delete_button.hide()
        self.size_grip.hide()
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

    def mousePressEvent(self, event):
        """鼠标按下事件，用于拖动窗口"""
        if event.button() == Qt.LeftButton:
            # 检查点击是否在便签外部
            if not self.todo_list.geometry().contains(event.pos()):
                # 取消选中所有项目
                self.todo_list.clearSelection()
            
            # 非编辑状态下无法选中（但仍然可以拖动窗口）
            if not self.edit_mode:
                self.todo_list.clearSelection()
            
            # 执行拖动
            self.dragging = True
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
        else:
            # 处理其他鼠标按键，确保选中状态可以取消
            super().mousePressEvent(event)

    def mouseMoveEvent(self, event):
        """鼠标移动事件，用于拖动窗口"""
        if self.dragging and event.buttons() & Qt.LeftButton:
            # 处理窗口拖动
            self.move(event.globalPos() - self.drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        """鼠标释放事件，结束拖动"""
        self.dragging = False

    def change_color(self, color):
        """改变便签颜色"""
        self.bg_color = color
        self.setStyleSheet(f"background-color: rgba{self.bg_color.getRgb()}; border-radius: 15px;")

    def choose_custom_color(self):
        """选择自定义颜色"""
        color = QColorDialog.getColor(self.bg_color, self, "选择颜色")
        if color.isValid():
            self.change_color(color)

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
                self.todo_list.addItem(text)
            self.input_field.clear()

    def delete_todo(self):
        """删除选中的待办事项"""
        current_item = self.todo_list.currentItem()
        if current_item:
            self.todo_list.takeItem(self.todo_list.row(current_item))

    def change_transparency(self, alpha):
        """改变背景透明度"""
        self.bg_color.setAlpha(alpha)
        self.setStyleSheet(f"background-color: rgba{self.bg_color.getRgb()}; border-radius: 15px;")

    def choose_custom_transparency(self):
        """选择自定义透明度"""
        # 创建一个简单的对话框来输入透明度值
        from PyQt5.QtWidgets import QDialog, QSlider, QVBoxLayout, QLabel
        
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

    def set_font_size(self, size):
        """设置字体大小"""
        # 设置待办事项列表的字体大小
        font = self.todo_list.font()
        font.setPointSize(size)
        self.todo_list.setFont(font)
        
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
        
    def set_font_color(self, color):
        """设置字体颜色"""
        # 使用样式表设置待办事项列表的字体颜色
        self.todo_list.setStyleSheet(f"border: none; padding: 10px; color: {color.name()};")
        
        # 设置输入框的字体颜色
        self.input_field.setStyleSheet(f"padding: 5px; color: {color.name()};")
        
        # 保存字体颜色以便后续使用
        self.font_color = color

    def choose_custom_font_color(self):
        """选择自定义字体颜色"""
        color = QColorDialog.getColor()
        if color.isValid():
            self.set_font_color(color)
            
    def closeEvent(self, event):
        """重写关闭事件，使窗口关闭时最小化到系统托盘"""
        event.ignore()
        self.hide()

def create_tray_icon(app, notes):
    """创建系统托盘图标"""
    tray_icon = QSystemTrayIcon(app)
    # 加载SVG图标文件
    tray_icon.setIcon(QIcon('note.svg'))
    
    # 创建右键菜单并设置样式
    menu = QMenu()
    # 设置菜单样式，使其更现代化
    menu.setStyleSheet("""
        QMenu {
            background-color: #f0f0f0;
            border: 1px solid #ccc;
            border-radius: 5px;
            padding: 5px;
        }
        QMenu::item {
            padding: 5px 20px;
            border-radius: 3px;
        }
        QMenu::item:selected {
            background-color: #4d90fe;
            color: white;
        }
        QMenu::separator {
            height: 1px;
            background: #ccc;
            margin: 5px 0px;
        }
    """)
    
    # 解决菜单自动隐藏问题
    menu.setAttribute(Qt.WA_TranslucentBackground)
    menu.setWindowFlags(menu.windowFlags() | Qt.WindowStaysOnTopHint)
    
    show_action = QAction("显示", app)
    show_action.triggered.connect(lambda: [note.show() for note in notes])
    menu.addAction(show_action)
    
    # 添加隐藏选项
    hide_action = QAction("隐藏", app)
    hide_action.triggered.connect(lambda: [note.hide() for note in notes])
    menu.addAction(hide_action)
    
    # 添加分隔符
    menu.addSeparator()
    
    # 其他功能
    new_action = QAction("新建便签", app)
    new_action.triggered.connect(lambda: notes.append(StickyNote()))
    menu.addAction(new_action)
    
    save_action = QAction("保存", app)
    save_action.triggered.connect(lambda: [note.save_note() for note in notes])
    menu.addAction(save_action)
    
    open_action = QAction("打开", app)
    open_action.triggered.connect(lambda: [note.open_note() for note in notes])
    menu.addAction(open_action)
    
    # 添加分隔符
    menu.addSeparator()
    
    exit_action = QAction("退出", app)
    exit_action.triggered.connect(app.quit)
    menu.addAction(exit_action)
    
    tray_icon.setContextMenu(menu)
    
    # 左键点击显示窗口
    tray_icon.activated.connect(lambda reason: [note.show() for note in notes] if reason == QSystemTrayIcon.Trigger else None)
    
    return tray_icon

if __name__ == '__main__':
    try:
        # 确保中文显示正常
        font = QFont("SimHei")

        app = QApplication(sys.argv)
        app.setFont(font)
        
        # 启用系统托盘图标
        app.setQuitOnLastWindowClosed(False)

        # 创建第一个便签
        notes = [StickyNote()]
        
        # 创建系统托盘图标
        tray_icon = create_tray_icon(app, notes)
        tray_icon.show()

        sys.exit(app.exec_())
    except Exception as e:
        print(f"程序运行时出现错误: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)