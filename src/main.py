import sys
import os
import traceback
from PyQt5.QtWidgets import QApplication, QMenu, QAction, QSystemTrayIcon
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt

# 添加src目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    from widgets.sticky_note import StickyNote
except ImportError as e:
    print(f"导入StickyNote时出错: {e}")
    print(f"当前工作目录: {os.getcwd()}")
    print(f"sys.path: {sys.path}")
    traceback.print_exc()
    sys.exit(1)

def create_tray_icon(app, notes):
    """创建系统托盘图标"""
    tray_icon = QSystemTrayIcon(app)
    # 加载SVG图标文件
    tray_icon.setIcon(QIcon('src/resources/note.svg'))
    
    # 创建右键菜单并设置样式
    menu = QMenu()
    # 设置菜单样式，使其更现代化
    menu.setStyleSheet("""
        QMenu {
            background-color: #f0f0f0;
            border: 1px solid #ccc;
            border-radius: 5px;
            padding: 5px;
            font-size: 18px;  /* 调整字体大小 */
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
    
    open_action = QAction("打开", app)
    open_action.triggered.connect(lambda: notes.append(StickyNote()) or notes[-1].open_note())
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