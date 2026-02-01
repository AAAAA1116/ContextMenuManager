#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
右键菜单管理器 - 图形界面版本（美化版）
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import os
import subprocess
import winreg
import glob
from pathlib import Path
from typing import Optional, Dict, List, Tuple


class ModernStyle:
    """现代化样式配置"""
    # 配色方案
    PRIMARY = "#0078D4"      # 主色调（蓝色）
    PRIMARY_HOVER = "#005A9E"
    SUCCESS = "#107C10"      # 成功（绿色）
    DANGER = "#D13438"       # 危险（红色）
    WARNING = "#FFB900"      # 警告（黄色）
    BG_LIGHT = "#F3F3F3"     # 浅色背景
    BG_WHITE = "#FFFFFF"     # 白色背景
    TEXT_PRIMARY = "#323130" # 主文本色
    TEXT_SECONDARY = "#605E5C" # 次要文本色
    BORDER = "#E1DFDD"      # 边框色
    
    # 字体
    FONT_TITLE = ("Microsoft YaHei UI", 18, "bold")
    FONT_SUBTITLE = ("Microsoft YaHei UI", 11, "bold")
    FONT_NORMAL = ("Microsoft YaHei UI", 9)
    FONT_SMALL = ("Microsoft YaHei UI", 8)


class ToolTip:
    """工具提示类"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.id = None
        self.x = self.y = 0
        self.widget.bind('<Enter>', self.enter)
        self.widget.bind('<Leave>', self.leave)
        self.widget.bind('<ButtonPress>', self.leave)
    
    def enter(self, event=None):
        self.schedule()
    
    def leave(self, event=None):
        self.unschedule()
        self.hidetip()
    
    def schedule(self):
        self.unschedule()
        self.id = self.widget.after(500, self.showtip)  # 500ms延迟
    
    def unschedule(self):
        id = self.id
        self.id = None
        if id:
            self.widget.after_cancel(id)
    
    def showtip(self, event=None):
        x, y, cx, cy = self.widget.bbox("insert") if hasattr(self.widget, 'bbox') else (0, 0, 0, 0)
        x += self.widget.winfo_rootx() + 25
        y += self.widget.winfo_rooty() + 20
        
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry("+%d+%d" % (x, y))
        
        # 如果是回收站，显示展开的图标
        if self.text == "回收站":
            display_text = """┌─────┐
│     │
│  ▓▓  │
│ ▓▓▓▓ │
│ ▓▓▓▓ │
│ ▓▓▓▓ │
└─────┘
回收站"""
        else:
            display_text = self.text
        
        label = tk.Label(
            tw,
            text=display_text,
            justify=tk.LEFT,
            background="#FFFFE0",  # 浅黄色背景
            foreground="#000000",
            relief=tk.SOLID,
            borderwidth=1,
            font=("Consolas", 9)  # 使用等宽字体显示ASCII艺术
        )
        label.pack(ipadx=5, ipady=2)
    
    def hidetip(self):
        tw = self.tipwindow
        self.tipwindow = None
        if tw:
            tw.destroy()


class ContextMenuManager:
    """右键菜单管理器主类"""
    
    # 预设位置配置
    LOCATIONS_CONFIG = {
        "文件夹图标": {
            "key": "Directory\\shell",
            "param": "%1",
            "desc": "右键点击文件夹图标"
        },
        "文件夹背景": {
            "key": "Directory\\Background\\shell",
            "param": "%V",
            "desc": "右键点击文件夹内空白处"
        },
        "所有文件": {
            "key": "*\\shell",
            "param": "%1",
            "desc": "右键点击任意文件"
        },
        "驱动器": {
            "key": "Drive\\shell",
            "param": "%1",
            "desc": "右键点击驱动器（C盘、D盘等）"
        },
        "桌面背景": {
            "key": "DesktopBackground\\shell",
            "param": "%V",
            "desc": "右键点击桌面空白处"
        },
        "文件夹（通用）": {
            "key": "Folder\\shell",
            "param": "%1",
            "desc": "右键点击文件夹（通用类型）"
        },
    }
    
    # 预设软件配置
    APPS_CONFIG = {
        "Cursor": {
            "folder": "cursor",
            "exe": "Cursor.exe",
            "paths": [
                r"%LocalAppData%\Programs\cursor\Cursor.exe",
                r"C:\Program Files\cursor\Cursor.exe",
                r"D:\Program Files\cursor\Cursor.exe",
            ]
        },
        "PyCharm": {
            "folder": "PyCharm",
            "exe": "pycharm64.exe",
            "paths": [
                r"%LocalAppData%\Programs\JetBrains\PyCharm*\bin\pycharm64.exe",
                r"C:\Program Files\JetBrains\PyCharm*\bin\pycharm64.exe",
                r"D:\Program Files\JetBrains\PyCharm*\bin\pycharm64.exe",
            ]
        },
        "VS Code": {
            "folder": "Code",
            "exe": "Code.exe",
            "paths": [
                r"%LocalAppData%\Programs\Microsoft VS Code\Code.exe",
                r"C:\Program Files\Microsoft VS Code\Code.exe",
                r"D:\Program Files\Microsoft VS Code\Code.exe",
            ]
        },
        "IntelliJ IDEA": {
            "folder": "idea",
            "exe": "idea64.exe",
            "paths": [
                r"%LocalAppData%\Programs\JetBrains\IntelliJ IDEA*\bin\idea64.exe",
                r"C:\Program Files\JetBrains\IntelliJ IDEA*\bin\idea64.exe",
                r"D:\Program Files\JetBrains\IntelliJ IDEA*\bin\idea64.exe",
            ]
        },
        "WebStorm": {
            "folder": "WebStorm",
            "exe": "webstorm64.exe",
            "paths": [
                r"%LocalAppData%\Programs\JetBrains\WebStorm*\bin\webstorm64.exe",
                r"C:\Program Files\JetBrains\WebStorm*\bin\webstorm64.exe",
                r"D:\Program Files\JetBrains\WebStorm*\bin\webstorm64.exe",
            ]
        },
        "Android Studio": {
            "folder": "Android Studio",
            "exe": "studio64.exe",
            "paths": [
                r"%LocalAppData%\Programs\Android\Android Studio\bin\studio64.exe",
                r"C:\Program Files\Android\Android Studio\bin\studio64.exe",
                r"D:\Program Files\Android\Android Studio\bin\studio64.exe",
            ]
        },
    }
    
    def __init__(self, root: tk.Tk):
        self.style = ModernStyle()
        self.root = root
        self.root.title("右键菜单管理器")
        self.root.geometry("800x700")
        self.root.resizable(False, False)
        self.root.configure(bg=self.style.BG_LIGHT)
        
        # 初始化自定义位置列表
        self.custom_locations_list = []
        
        # 初始化撤销历史
        self.undo_history = []
        
        # 居中显示窗口
        self.center_window()
        
        # 配置样式
        self.setup_styles()
        
        # 设置界面
        self.setup_ui()
        self.refresh_installed_list()
    
    def center_window(self):
        """窗口居中显示"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")
    
    def setup_styles(self):
        """配置现代化样式"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # 配置按钮样式
        style.configure('Primary.TButton',
                       background=self.style.PRIMARY,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       padding=(20, 10))
        style.map('Primary.TButton',
                 background=[('active', self.style.PRIMARY_HOVER),
                            ('pressed', self.style.PRIMARY_HOVER)])
        
        style.configure('Success.TButton',
                       background=self.style.SUCCESS,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       padding=(15, 8))
        style.map('Success.TButton',
                 background=[('active', '#0E6B0E')])
        
        style.configure('Danger.TButton',
                       background=self.style.DANGER,
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none',
                       padding=(15, 8))
        style.map('Danger.TButton',
                 background=[('active', '#B02A2E')])
        
        # 配置框架样式
        style.configure('Card.TFrame',
                       background=self.style.BG_WHITE,
                       relief='flat')
        
        style.configure('Title.TLabel',
                       background=self.style.BG_WHITE,
                       foreground=self.style.TEXT_PRIMARY,
                       font=self.style.FONT_TITLE)
        
        style.configure('Subtitle.TLabel',
                       background=self.style.BG_WHITE,
                       foreground=self.style.TEXT_SECONDARY,
                       font=self.style.FONT_SUBTITLE)
    
    def create_card(self, parent, padding=15):
        """创建卡片式容器"""
        card = tk.Frame(parent, bg=self.style.BG_WHITE, relief='flat', bd=0)
        # 添加阴影效果（使用边框模拟）
        shadow = tk.Frame(parent, bg='#E1DFDD', height=2)
        return card, shadow
    
    def setup_ui(self):
        """设置用户界面"""
        # 顶部标题栏
        header = tk.Frame(self.root, bg=self.style.PRIMARY, height=60)
        header.pack(fill=tk.X)
        header.pack_propagate(False)
        
        title_label = tk.Label(
            header,
            text="右键菜单管理器",
            font=self.style.FONT_TITLE,
            bg=self.style.PRIMARY,
            fg='white'
        )
        title_label.pack(pady=15)
        
        # 主容器 - 使用PanedWindow实现可调整布局
        main_container = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, sashwidth=5, bg=self.style.BG_LIGHT)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 左侧：添加软件区域
        left_frame = tk.Frame(main_container, bg=self.style.BG_LIGHT)
        main_container.add(left_frame, width=320)  # 左侧宽度
        
        # 添加软件卡片
        add_card, add_shadow = self.create_card(left_frame)
        add_card.pack(fill=tk.BOTH, expand=True, pady=(0, 2))
        add_shadow.pack(fill=tk.X, pady=(0, 15))
        
        # 卡片标题
        card_title = tk.Label(
            add_card,
            text="添加右键菜单",
            font=self.style.FONT_SUBTITLE,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_PRIMARY,
            anchor='w'
        )
        card_title.pack(fill=tk.X, padx=20, pady=(20, 15))
        
        # 内容区域
        content_frame = tk.Frame(add_card, bg=self.style.BG_WHITE)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # 软件选择
        tk.Label(
            content_frame,
            text="选择软件",
            font=self.style.FONT_NORMAL,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_SECONDARY
        ).pack(anchor='w', pady=(0, 5))
        
        self.app_var = tk.StringVar()
        self.app_combo = ttk.Combobox(
            content_frame,
            textvariable=self.app_var,
            values=list(self.APPS_CONFIG.keys()) + ["自定义软件"],
            state="readonly",
            width=28,
            font=self.style.FONT_NORMAL
        )
        self.app_combo.pack(fill=tk.X, pady=(0, 15))
        self.app_combo.bind("<<ComboboxSelected>>", self.on_app_selected)
        
        # 自定义软件名称（初始隐藏）
        self.custom_name_frame = tk.Frame(content_frame, bg=self.style.BG_WHITE)
        self.custom_name_label = tk.Label(
            self.custom_name_frame,
            text="软件名称",
            font=self.style.FONT_NORMAL,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_SECONDARY
        )
        self.custom_name_var = tk.StringVar()
        self.custom_name_entry = ttk.Entry(
            self.custom_name_frame,
            textvariable=self.custom_name_var,
            font=self.style.FONT_NORMAL
        )
        
        # 路径显示
        tk.Label(
            content_frame,
            text="可执行文件路径",
            font=self.style.FONT_NORMAL,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_SECONDARY
        ).pack(anchor='w', pady=(0, 5))
        
        path_frame = tk.Frame(content_frame, bg=self.style.BG_WHITE)
        path_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.path_var = tk.StringVar()
        self.path_entry = ttk.Entry(
            path_frame,
            textvariable=self.path_var,
            state="readonly",
            font=self.style.FONT_NORMAL
        )
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        self.browse_btn = ttk.Button(
            path_frame,
            text="浏览",
            command=self.browse_path,
            width=8
        )
        self.browse_btn.pack(side=tk.LEFT)
        
        # 应用位置选择
        tk.Label(
            content_frame,
            text="应用位置（可多选）",
            font=self.style.FONT_NORMAL,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_SECONDARY
        ).pack(anchor='w', pady=(15, 5))
        
        # 位置选择框架（带滚动条）
        location_container = tk.Frame(content_frame, bg=self.style.BG_WHITE)
        location_container.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # 创建Canvas和滚动条
        location_canvas = tk.Canvas(
            location_container,
            bg=self.style.BG_WHITE,
            highlightthickness=0,
            height=120
        )
        location_scrollbar = ttk.Scrollbar(
            location_container,
            orient="vertical",
            command=location_canvas.yview
        )
        location_scrollable_frame = tk.Frame(location_canvas, bg=self.style.BG_WHITE)
        
        location_scrollable_frame.bind(
            "<Configure>",
            lambda e: location_canvas.configure(scrollregion=location_canvas.bbox("all"))
        )
        
        location_canvas.create_window((0, 0), window=location_scrollable_frame, anchor="nw")
        location_canvas.configure(yscrollcommand=location_scrollbar.set)
        
        # 存储位置复选框的变量
        self.location_vars = {}
        
        # 创建预设位置的复选框
        for i, (loc_name, loc_config) in enumerate(self.LOCATIONS_CONFIG.items()):
            var = tk.BooleanVar()
            self.location_vars[loc_name] = var
            
            # 默认选中文件夹图标和文件夹背景
            if loc_name in ["文件夹图标", "文件夹背景"]:
                var.set(True)
            
            cb = tk.Checkbutton(
                location_scrollable_frame,
                text=f"{loc_name} - {loc_config['desc']}",
                variable=var,
                font=self.style.FONT_SMALL,
                bg=self.style.BG_WHITE,
                fg=self.style.TEXT_PRIMARY,
                selectcolor=self.style.BG_WHITE,
                activebackground=self.style.BG_WHITE,
                anchor='w'
            )
            cb.pack(fill=tk.X, padx=5, pady=2)
        
        location_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        location_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 自定义位置输入
        custom_location_frame = tk.Frame(content_frame, bg=self.style.BG_WHITE)
        custom_location_frame.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(
            custom_location_frame,
            text="自定义位置（注册表路径，如：.txt\\shell）",
            font=self.style.FONT_SMALL,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_SECONDARY
        ).pack(anchor='w', pady=(0, 3))
        
        custom_input_frame = tk.Frame(custom_location_frame, bg=self.style.BG_WHITE)
        custom_input_frame.pack(fill=tk.X)
        
        self.custom_location_var = tk.StringVar()
        self.custom_location_entry = ttk.Entry(
            custom_input_frame,
            textvariable=self.custom_location_var,
            font=self.style.FONT_SMALL
        )
        # 添加提示文本（通过绑定事件实现）
        self.custom_location_entry.insert(0, "例如: .txt\\shell")
        self.custom_location_entry.config(foreground='gray')
        self.custom_location_entry.bind('<FocusIn>', lambda e: self.on_entry_focus_in())
        self.custom_location_entry.bind('<FocusOut>', lambda e: self.on_entry_focus_out())
        self.custom_location_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        add_custom_btn = ttk.Button(
            custom_input_frame,
            text="添加",
            command=self.add_custom_location,
            width=8
        )
        add_custom_btn.pack(side=tk.LEFT)
        
        # 显示已添加的自定义位置
        self.custom_locations_list = []
        self.custom_locations_frame = tk.Frame(content_frame, bg=self.style.BG_WHITE)
        self.custom_locations_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 按钮区域
        btn_frame = tk.Frame(content_frame, bg=self.style.BG_WHITE)
        btn_frame.pack(fill=tk.X, pady=(5, 0))
        
        self.detect_btn = ttk.Button(
            btn_frame,
            text="自动检测",
            command=self.detect_path,
            width=15
        )
        self.detect_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.add_btn = ttk.Button(
            btn_frame,
            text="添加",
            command=self.add_context_menu,
            style='Primary.TButton',
            width=15
        )
        self.add_btn.pack(side=tk.LEFT)
        
        # 右侧：已添加软件区域（宽度约360，比之前缩小一点）
        right_frame = tk.Frame(main_container, bg=self.style.BG_LIGHT)
        main_container.add(right_frame, width=360)  # 右侧宽度（略微缩小）
        
        # 已添加软件卡片
        list_card, list_shadow = self.create_card(right_frame)
        list_card.pack(fill=tk.BOTH, expand=True, pady=(0, 2))
        list_shadow.pack(fill=tk.X)
        
        # 卡片标题
        list_title = tk.Label(
            list_card,
            text="已添加的软件",
            font=self.style.FONT_SUBTITLE,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_PRIMARY,
            anchor='w'
        )
        list_title.pack(fill=tk.X, padx=20, pady=(20, 15))
        
        # 列表区域
        list_content = tk.Frame(list_card, bg=self.style.BG_WHITE)
        list_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # 列表和滚动条
        list_frame = tk.Frame(list_content, bg=self.style.BG_WHITE)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.installed_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=self.style.FONT_NORMAL,
            bg='white',
            fg=self.style.TEXT_PRIMARY,
            selectbackground=self.style.PRIMARY,
            selectforeground='white',
            borderwidth=1,
            relief='solid',
            highlightthickness=0
        )
        self.installed_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.installed_listbox.yview)
        
        # 绑定双击事件
        self.installed_listbox.bind('<Double-Button-1>', self.edit_app_locations)
        
        # 操作按钮
        action_frame = tk.Frame(list_content, bg=self.style.BG_WHITE)
        action_frame.pack(fill=tk.X)
        
        refresh_btn = ttk.Button(
            action_frame,
            text="刷新",
            command=self.refresh_installed_list,
            width=12
        )
        refresh_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # 撤销按钮 - 自定义组合按钮（主体+小三角）
        undo_frame = tk.Frame(action_frame, bg=self.style.BG_WHITE)
        undo_frame.pack(side=tk.LEFT, padx=(0, 10))
        
        # 主按钮（撤销功能）
        self.undo_btn = ttk.Button(
            undo_frame,
            text="↶ 撤销",
            command=self.undo_last_action,
            width=10
        )
        self.undo_btn.pack(side=tk.LEFT)
        
        # 小三角按钮（展开菜单）
        self.undo_dropdown_btn = tk.Button(
            undo_frame,
            text="▼",
            width=2,
            relief=tk.RAISED,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_PRIMARY,
            font=("Microsoft YaHei UI", 8),
            command=self.show_undo_menu
        )
        self.undo_dropdown_btn.pack(side=tk.LEFT, fill=tk.Y)
        
        # 创建下拉菜单（动态更新）
        self.undo_menu = tk.Menu(
            self.root,
            tearoff=0,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_PRIMARY,
            font=self.style.FONT_NORMAL
        )
        
        self.remove_btn = ttk.Button(
            action_frame,
            text="移除",
            command=self.remove_context_menu,
            style='Danger.TButton',
            width=12
        )
        self.remove_btn.pack(side=tk.LEFT)
    
    def on_app_selected(self, event=None):
        """软件选择改变时的处理"""
        selected = self.app_var.get()
        if selected == "自定义软件":
            # 显示自定义软件名称输入框
            self.custom_name_label.pack(anchor='w', pady=(0, 5))
            self.custom_name_entry.pack(fill=tk.X, pady=(0, 15))
            self.custom_name_frame.pack(fill=tk.X, pady=(0, 0))
            self.path_entry.config(state="normal")
            self.path_var.set("")
            self.custom_name_var.set("")
        else:
            # 隐藏自定义软件名称输入框
            self.custom_name_frame.pack_forget()
            self.path_entry.config(state="readonly")
            self.detect_path()
    
    def detect_path(self):
        """自动检测软件路径"""
        selected = self.app_var.get()
        
        if selected == "自定义软件":
            return
        
        if selected not in self.APPS_CONFIG:
            return
        
        config = self.APPS_CONFIG[selected]
        exe_name = config["exe"]
        
        # 检测路径列表
        paths_to_check = []
        for path_template in config["paths"]:
            # 展开环境变量
            path = os.path.expandvars(path_template)
            # 处理通配符
            if "*" in path:
                matches = glob.glob(path)
                paths_to_check.extend(matches)
            else:
                paths_to_check.append(path)
        
        # 额外检查常见路径
        common_paths = [
            os.path.expandvars(r"%LocalAppData%\Programs"),
            r"C:\Program Files",
            r"D:\Program Files",
            r"C:\Program Files (x86)",
        ]
        
        for base_path in common_paths:
            if os.path.exists(base_path):
                # 搜索文件夹
                for folder in config.get("folder", "").split(","):
                    search_path = os.path.join(base_path, folder.strip())
                    if "*" in search_path:
                        matches = glob.glob(search_path)
                        for match in matches:
                            exe_path = os.path.join(match, "bin", exe_name) if "bin" not in match else os.path.join(match, exe_name)
                            if os.path.exists(exe_path):
                                paths_to_check.append(exe_path)
                    else:
                        exe_path = os.path.join(search_path, "bin", exe_name)
                        if os.path.exists(exe_path):
                            paths_to_check.append(exe_path)
                        exe_path = os.path.join(search_path, exe_name)
                        if os.path.exists(exe_path):
                            paths_to_check.append(exe_path)
        
        # 通过注册表查找
        try:
            reg_paths = self.find_in_registry(config["folder"], exe_name)
            paths_to_check.extend(reg_paths)
        except:
            pass
        
        # 查找第一个存在的路径
        for path in paths_to_check:
            if os.path.exists(path):
                self.path_var.set(path)
                messagebox.showinfo("检测成功", f"已找到 {selected} 的安装路径:\n{path}")
                return
        
        # 如果没找到
        self.path_var.set("")
        messagebox.showwarning("未找到", f"无法自动检测 {selected} 的安装路径，请手动浏览选择。")
    
    def find_in_registry(self, folder_name: str, exe_name: str) -> List[str]:
        """通过注册表查找软件路径"""
        paths = []
        try:
            key = winreg.OpenKey(
                winreg.HKEY_CURRENT_USER,
                r"Software\Microsoft\Windows\CurrentVersion\Uninstall"
            )
            
            i = 0
            while True:
                try:
                    subkey_name = winreg.EnumKey(key, i)
                    if folder_name.lower() in subkey_name.lower():
                        subkey = winreg.OpenKey(key, subkey_name)
                        try:
                            install_location, _ = winreg.QueryValueEx(subkey, "InstallLocation")
                            exe_path = os.path.join(install_location, "bin", exe_name)
                            if os.path.exists(exe_path):
                                paths.append(exe_path)
                            exe_path = os.path.join(install_location, exe_name)
                            if os.path.exists(exe_path):
                                paths.append(exe_path)
                        except:
                            pass
                        finally:
                            winreg.CloseKey(subkey)
                    i += 1
                except OSError:
                    break
        except:
            pass
        
        return paths
    
    def browse_path(self):
        """浏览选择文件路径"""
        file_path = filedialog.askopenfilename(
            title="选择可执行文件",
            filetypes=[("可执行文件", "*.exe"), ("所有文件", "*.*")]
        )
        if file_path:
            self.path_var.set(file_path)
            if self.app_var.get() == "自定义软件":
                # 如果用户没有输入名称，自动提取
                if not self.custom_name_var.get().strip():
                    name = os.path.splitext(os.path.basename(file_path))[0]
                    self.custom_name_var.set(name)
    
    def add_custom_location(self):
        """添加自定义位置"""
        custom_path = self.custom_location_var.get().strip()
        if not custom_path:
            messagebox.showwarning("提示", "请输入自定义位置路径！")
            return
        
        # 检查是否已存在
        if custom_path in self.custom_locations_list:
            messagebox.showwarning("提示", "该位置已添加！")
            return
        
        # 添加到列表
        self.custom_locations_list.append(custom_path)
        
        # 创建显示标签和删除按钮
        item_frame = tk.Frame(self.custom_locations_frame, bg=self.style.BG_WHITE)
        item_frame.pack(fill=tk.X, pady=2)
        
        label = tk.Label(
            item_frame,
            text=custom_path,
            font=self.style.FONT_SMALL,
            bg=self.style.BG_WHITE,
            fg=self.style.TEXT_PRIMARY,
            anchor='w'
        )
        label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        remove_btn = ttk.Button(
            item_frame,
            text="删除",
            command=lambda path=custom_path, frame=item_frame: self.remove_custom_location(path, frame),
            width=6
        )
        remove_btn.pack(side=tk.RIGHT)
        
        # 清空输入框
        self.custom_location_var.set("")
    
    def remove_custom_location(self, path: str, frame: tk.Frame):
        """移除自定义位置"""
        if path in self.custom_locations_list:
            self.custom_locations_list.remove(path)
        frame.destroy()
    
    def on_entry_focus_in(self):
        """输入框获得焦点时清除提示文本"""
        if self.custom_location_entry.get() == "例如: .txt\\shell":
            self.custom_location_entry.delete(0, tk.END)
            self.custom_location_entry.config(foreground='black')
    
    def on_entry_focus_out(self):
        """输入框失去焦点时，如果为空则显示提示文本"""
        if not self.custom_location_entry.get():
            self.custom_location_entry.insert(0, "例如: .txt\\shell")
            self.custom_location_entry.config(foreground='gray')
    
    def add_context_menu(self):
        """添加右键菜单"""
        app_name = self.app_var.get()
        app_path = self.path_var.get()
        
        # 如果是自定义软件，使用用户输入的名称
        if app_name == "自定义软件":
            app_name = self.custom_name_var.get().strip()
            if not app_name:
                messagebox.showerror("错误", "请输入软件名称！")
                return
        
        if not app_name or app_name == "":
            messagebox.showerror("错误", "请选择要添加的软件！")
            return
        
        if not app_path or not os.path.exists(app_path):
            messagebox.showerror("错误", "请选择有效的可执行文件路径！")
            return
        
        try:
            # 获取所有选中的位置
            selected_locations = []
            
            # 获取预设位置中选中的
            for loc_name, var in self.location_vars.items():
                if var.get():
                    selected_locations.append(loc_name)
            
            # 添加自定义位置
            selected_locations.extend(self.custom_locations_list)
            
            if not selected_locations:
                messagebox.showwarning("提示", "请至少选择一个应用位置！")
                return
            
            # 生成注册表内容
            reg_content = self.generate_registry_content(app_name, app_path, selected_locations)
            
            # 写入临时文件
            temp_reg = os.path.join(os.environ.get("TEMP", "."), f"{app_name}_context_menu.reg")
            with open(temp_reg, "w", encoding="utf-8") as f:
                f.write(reg_content)
            
            # 导入注册表
            result = subprocess.run(
                ["regedit", "/s", temp_reg],
                capture_output=True,
                text=True
            )
            
            # 清理临时文件
            try:
                os.remove(temp_reg)
            except:
                pass
            
            if result.returncode == 0:
                # 记录操作历史
                self.undo_history.append({
                    'type': 'add',
                    'app_name': app_name,
                    'app_path': app_path,
                    'locations': selected_locations.copy()
                })
                # 只保留最近10条历史
                if len(self.undo_history) > 10:
                    self.undo_history.pop(0)
                
                messagebox.showinfo("成功", f"{app_name} 的右键菜单已成功添加！")
                self.refresh_installed_list()
            else:
                messagebox.showerror("失败", "注册表导入失败，请以管理员身份运行此程序！")
        
        except Exception as e:
            messagebox.showerror("错误", f"添加失败: {str(e)}")
    
    def generate_registry_content(self, app_name: str, app_path: str, locations: List[str]) -> str:
        """生成注册表内容
        
        Args:
            app_name: 软件名称
            app_path: 软件路径
            locations: 应用位置列表（预设位置名称或自定义路径）
        """
        # 转义路径中的反斜杠
        app_path_reg = app_path.replace("\\", "\\\\")
        
        reg_content = "Windows Registry Editor Version 5.00\n\n"
        
        for location in locations:
            # 如果是预设位置
            if location in self.LOCATIONS_CONFIG:
                loc_config = self.LOCATIONS_CONFIG[location]
                reg_key = loc_config["key"]
                param = loc_config["param"]
                desc = loc_config["desc"]
                
                reg_content += f"""; {desc}
[HKEY_CLASSES_ROOT\\{reg_key}\\{app_name}]
@="Open with {app_name}"
"Icon"="{app_path_reg}"

[HKEY_CLASSES_ROOT\\{reg_key}\\{app_name}\\command]
@="\\"{app_path_reg}\\" \\"{param}\\""

"""
            else:
                # 自定义位置
                # 转义注册表路径中的反斜杠
                custom_key = location.replace("\\", "\\\\")
                reg_content += f"""; 自定义位置: {location}
[HKEY_CLASSES_ROOT\\{custom_key}\\{app_name}]
@="Open with {app_name}"
"Icon"="{app_path_reg}"

[HKEY_CLASSES_ROOT\\{custom_key}\\{app_name}\\command]
@="\\"{app_path_reg}\\" \\"%1\\""

"""
        
        return reg_content
    
    def edit_app_locations(self, event=None):
        """编辑软件的应用位置"""
        selection = self.installed_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要编辑的软件！")
            return
        
        display_name = self.installed_listbox.get(selection[0])
        # 从显示名称中提取原始软件名称（移除位置标注）
        app_name = display_name.split(" [")[0]
        
        # 打开编辑窗口
        EditLocationWindow(self.root, self, app_name)
    
    def remove_context_menu(self):
        """移除右键菜单"""
        selection = self.installed_listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要移除的软件！")
            return
        
        display_name = self.installed_listbox.get(selection[0])
        # 从显示名称中提取原始软件名称（移除位置标注）
        app_name = display_name.split(" [")[0]
        
        if not messagebox.askyesno("确认", f"确定要移除 {app_name} 的右键菜单吗？"):
            return
        
        try:
            # 在删除前，先获取软件信息以便撤销
            app_path = self.get_app_path_from_registry(app_name)
            current_locations = self.get_app_locations_from_registry(app_name)
            
            # 生成删除注册表内容（删除所有可能位置的注册表项）
            reg_content = "Windows Registry Editor Version 5.00\n\n"
            
            # 删除所有预设位置的注册表项
            for loc_name, loc_config in self.LOCATIONS_CONFIG.items():
                reg_key = loc_config["key"]
                reg_content += f"[-HKEY_CLASSES_ROOT\\{reg_key}\\{app_name}]\n"
            
            reg_content += "\n"
            
            # 写入临时文件
            temp_reg = os.path.join(os.environ.get("TEMP", "."), f"{app_name}_remove.reg")
            with open(temp_reg, "w", encoding="utf-8") as f:
                f.write(reg_content)
            
            # 导入注册表
            result = subprocess.run(
                ["regedit", "/s", temp_reg],
                capture_output=True,
                text=True
            )
            
            # 清理临时文件
            try:
                os.remove(temp_reg)
            except:
                pass
            
            if result.returncode == 0:
                # 记录操作历史
                if app_path and current_locations:
                    self.undo_history.append({
                        'type': 'remove',
                        'app_name': app_name,
                        'app_path': app_path,
                        'locations': current_locations
                    })
                    # 只保留最近10条历史
                    if len(self.undo_history) > 10:
                        self.undo_history.pop(0)
                
                messagebox.showinfo("成功", f"{app_name} 的右键菜单已成功移除！")
                self.refresh_installed_list()
            else:
                messagebox.showerror("失败", "注册表操作失败，请以管理员身份运行此程序！")
        
        except Exception as e:
            messagebox.showerror("错误", f"移除失败: {str(e)}")
    
    def get_app_path_from_registry(self, app_name: str) -> Optional[str]:
        """从注册表中获取软件路径"""
        # 尝试从第一个存在的位置读取路径
        for loc_name, loc_config in self.LOCATIONS_CONFIG.items():
            reg_key = loc_config["key"]
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CLASSES_ROOT,
                    f"{reg_key}\\{app_name}\\command"
                )
                command, _ = winreg.QueryValueEx(key, "")
                winreg.CloseKey(key)
                # 提取路径（移除引号和参数）
                path = command.split('"')[1] if '"' in command else command.split()[0]
                if os.path.exists(path):
                    return path
            except:
                pass
        return None
    
    def get_app_locations_from_registry(self, app_name: str) -> List[str]:
        """从注册表中获取软件的所有位置"""
        locations = []
        # 检查所有预设位置
        for loc_name, loc_config in self.LOCATIONS_CONFIG.items():
            reg_key = loc_config["key"]
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CLASSES_ROOT,
                    f"{reg_key}\\{app_name}"
                )
                winreg.CloseKey(key)
                locations.append(loc_name)
            except:
                pass
        return locations
    
    def show_undo_menu(self):
        """显示撤销下拉菜单（显示所有可撤销的操作）"""
        # 清空菜单
        self.undo_menu.delete(0, tk.END)
        
        if not self.undo_history:
            self.undo_menu.add_command(
                label="（空）",
                state='disabled'
            )
        else:
            # 倒序显示历史记录（最新的在前）
            for i, action in enumerate(reversed(self.undo_history)):
                action_type = "添加" if action['type'] == 'add' else "移除"
                app_name = action['app_name']
                # 计算实际的索引（正序）
                actual_idx = len(self.undo_history) - 1 - i
                
                display_text = f"{action_type}: {app_name}"
                self.undo_menu.add_command(
                    label=display_text,
                    command=lambda idx=actual_idx: self.undo_specific_action(idx)
                )
        
        try:
            # 获取小三角按钮的位置
            x = self.undo_dropdown_btn.winfo_rootx()
            y = self.undo_dropdown_btn.winfo_rooty() + self.undo_dropdown_btn.winfo_height()
            self.undo_menu.tk_popup(x, y)
        except Exception as e:
            pass
    
    def undo_specific_action(self, index):
        """撤销指定索引的操作"""
        if index < 0 or index >= len(self.undo_history):
            return
        
        # 找到要撤销的操作（从后往前数）
        # 因为历史记录是正序的（最早的在前面），所以需要撤销最后N个操作直到到达指定的操作
        target_action = self.undo_history[index]
        
        # 计算需要撤销多少次才能撤销到目标操作
        # 我们要撤销目标操作，需要撤销从目标操作到最后的所有操作，然后再恢复后面的
        # 但实际上更简单的方法是：撤销从目标操作到最后的操作，然后重新执行后面的操作
        
        # 更简单的方法：只撤销目标操作，然后更新历史
        # 但这样会导致历史记录不准确，所以还是直接撤销最后一次操作比较简单
        
        # 如果目标操作不是最后一次，需要特殊处理
        # 为了简单起见，我们先只支持撤销最后一次操作
        # 如果用户选择了其他操作，我们提示他们需要先撤销后面的操作
        
        if index != len(self.undo_history) - 1:
            messagebox.showwarning(
                "提示",
                f"请先撤销后面的操作。\n目标操作是第 {index + 1} 个，当前最新的是第 {len(self.undo_history)} 个。"
            )
            return
        
        # 执行撤销
        self.undo_last_action()
    
    def show_recycle_bin(self):
        """显示回收站（显示所有可撤销的操作）"""
        if not self.undo_history:
            messagebox.showinfo("回收站", "回收站为空，没有可撤销的操作！")
            return
        
        # 创建回收站窗口
        recycle_window = tk.Toplevel(self.root)
        recycle_window.title("回收站")
        recycle_window.geometry("400x300")
        recycle_window.resizable(False, False)
        recycle_window.configure(bg=self.style.BG_LIGHT)
        recycle_window.transient(self.root)
        recycle_window.grab_set()
        
        # 居中显示
        recycle_window.update_idletasks()
        x = (recycle_window.winfo_screenwidth() // 2) - (400 // 2)
        y = (recycle_window.winfo_screenheight() // 2) - (300 // 2)
        recycle_window.geometry(f"400x300+{x}+{y}")
        
        # 标题
        title_frame = tk.Frame(recycle_window, bg=self.style.PRIMARY, height=40)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text="回收站",
            font=self.style.FONT_SUBTITLE,
            bg=self.style.PRIMARY,
            fg='white'
        )
        title_label.pack(pady=10)
        
        # 列表区域
        list_frame = tk.Frame(recycle_window, bg=self.style.BG_WHITE)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        recycle_listbox = tk.Listbox(
            list_frame,
            yscrollcommand=scrollbar.set,
            font=self.style.FONT_NORMAL,
            bg='white',
            fg=self.style.TEXT_PRIMARY,
            selectbackground=self.style.PRIMARY,
            selectforeground='white'
        )
        recycle_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=recycle_listbox.yview)
        
        # 显示历史记录（倒序显示，最新的在前）
        for i, action in enumerate(reversed(self.undo_history)):
            action_type = "添加" if action['type'] == 'add' else "移除"
            display_text = f"{action_type}: {action['app_name']}"
            recycle_listbox.insert(tk.END, display_text)
        
        # 按钮区域
        btn_frame = tk.Frame(recycle_window, bg=self.style.BG_LIGHT)
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        restore_btn = ttk.Button(
            btn_frame,
            text="恢复选中项",
            command=lambda: self.restore_from_recycle_bin(recycle_listbox, recycle_window),
            width=15
        )
        restore_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        clear_btn = ttk.Button(
            btn_frame,
            text="清空回收站",
            command=lambda: self.clear_recycle_bin(recycle_listbox),
            width=15
        )
        clear_btn.pack(side=tk.LEFT)
    
    def restore_from_recycle_bin(self, listbox, window):
        """从回收站恢复选中项"""
        selection = listbox.curselection()
        if not selection:
            messagebox.showwarning("提示", "请先选择要恢复的项！")
            return
        
        # 获取选中的索引（倒序索引）
        selected_idx = selection[0]
        # 转换为正序索引
        actual_idx = len(self.undo_history) - 1 - selected_idx
        
        if actual_idx < 0 or actual_idx >= len(self.undo_history):
            return
        
        # 执行撤销操作（恢复）
        self.undo_last_action()
        window.destroy()
    
    def clear_recycle_bin(self, listbox):
        """清空回收站"""
        if not messagebox.askyesno("确认", "确定要清空回收站吗？这将清除所有撤销历史！"):
            return
        
        self.undo_history.clear()
        listbox.delete(0, tk.END)
        messagebox.showinfo("成功", "回收站已清空！")
    
    def undo_last_action(self):
        """撤销最后一次操作"""
        if not self.undo_history:
            messagebox.showinfo("提示", "没有可撤销的操作！")
            return
        
        # 获取最后一次操作
        last_action = self.undo_history.pop()
        
        try:
            if last_action['type'] == 'add':
                # 撤销添加操作：删除该软件
                app_name = last_action['app_name']
                reg_content = "Windows Registry Editor Version 5.00\n\n"
                for loc_name, loc_config in self.LOCATIONS_CONFIG.items():
                    reg_key = loc_config["key"]
                    reg_content += f"[-HKEY_CLASSES_ROOT\\{reg_key}\\{app_name}]\n"
                reg_content += "\n"
                
                temp_reg = os.path.join(os.environ.get("TEMP", "."), f"{app_name}_undo.reg")
                with open(temp_reg, "w", encoding="utf-8") as f:
                    f.write(reg_content)
                
                result = subprocess.run(
                    ["regedit", "/s", temp_reg],
                    capture_output=True,
                    text=True
                )
                
                try:
                    os.remove(temp_reg)
                except:
                    pass
                
                if result.returncode == 0:
                    messagebox.showinfo("成功", f"已撤销添加 {app_name} 的操作！")
                    self.refresh_installed_list()
                else:
                    messagebox.showerror("失败", "撤销操作失败，请以管理员身份运行此程序！")
            
            elif last_action['type'] == 'remove':
                # 撤销移除操作：恢复该软件
                app_name = last_action['app_name']
                app_path = last_action['app_path']
                locations = last_action['locations']
                
                reg_content = self.generate_registry_content(app_name, app_path, locations)
                
                temp_reg = os.path.join(os.environ.get("TEMP", "."), f"{app_name}_undo.reg")
                with open(temp_reg, "w", encoding="utf-8") as f:
                    f.write(reg_content)
                
                result = subprocess.run(
                    ["regedit", "/s", temp_reg],
                    capture_output=True,
                    text=True
                )
                
                try:
                    os.remove(temp_reg)
                except:
                    pass
                
                if result.returncode == 0:
                    messagebox.showinfo("成功", f"已撤销移除 {app_name} 的操作！")
                    self.refresh_installed_list()
                else:
                    messagebox.showerror("失败", "撤销操作失败，请以管理员身份运行此程序！")
        
        except Exception as e:
            messagebox.showerror("错误", f"撤销失败: {str(e)}")
    
    def refresh_installed_list(self):
        """刷新已安装软件列表"""
        self.installed_listbox.delete(0, tk.END)
        
        try:
            # 存储每个软件在所有位置的存在情况
            app_locations = {}
            
            # 检查所有预设位置
            for loc_name, loc_config in self.LOCATIONS_CONFIG.items():
                reg_key = loc_config["key"]
                try:
                    key = winreg.OpenKey(
                        winreg.HKEY_CLASSES_ROOT,
                        reg_key
                    )
                    i = 0
                    while True:
                        try:
                            subkey_name = winreg.EnumKey(key, i)
                            if subkey_name not in app_locations:
                                app_locations[subkey_name] = []
                            app_locations[subkey_name].append(loc_name)
                            i += 1
                        except OSError:
                            break
                    winreg.CloseKey(key)
                except:
                    pass
            
            # 过滤掉系统默认项
            system_items = {"find", "Properties", "open", "explore", "search", "opennew", "edit", "print", "rename", "delete", "cut", "copy", "paste", "pasteShortcut"}
            
            # 显示软件列表，标注应用位置
            for app in sorted(app_locations.keys()):
                if app not in system_items:
                    locations = app_locations[app]
                    if locations:
                        # 简化显示：如果位置太多，只显示前几个
                        if len(locations) <= 3:
                            display_name = f"{app} [{', '.join(locations)}]"
                        else:
                            display_name = f"{app} [{', '.join(locations[:3])}...]"
                    else:
                        display_name = app
                    
                    self.installed_listbox.insert(tk.END, display_name)
        
        except Exception as e:
            # 如果无法读取，显示提示
            self.installed_listbox.insert(tk.END, "无法读取注册表（可能需要管理员权限）")


class EditLocationWindow:
    """编辑应用位置的窗口"""
    
    def __init__(self, parent, manager: ContextMenuManager, app_name: str):
        self.parent = parent
        self.manager = manager
        self.app_name = app_name
        
        # 创建窗口
        self.window = tk.Toplevel(parent)
        self.window.title(f"编辑 {app_name} 的应用位置")
        self.window.geometry("600x550")
        self.window.resizable(False, False)
        self.window.configure(bg=manager.style.BG_LIGHT)
        self.window.transient(parent)
        self.window.grab_set()
        
        # 居中显示
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.window.winfo_screenheight() // 2) - (550 // 2)
        self.window.geometry(f"600x550+{x}+{y}")
        
        # 读取当前软件存在的所有位置
        self.current_locations = self.get_current_locations()
        
        # 设置界面
        self.setup_ui()
    
    def get_current_locations(self):
        """获取当前软件存在的所有位置"""
        locations = []
        
        # 检查所有预设位置
        for loc_name, loc_config in self.manager.LOCATIONS_CONFIG.items():
            reg_key = loc_config["key"]
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CLASSES_ROOT,
                    f"{reg_key}\\{self.app_name}"
                )
                winreg.CloseKey(key)
                locations.append(loc_name)
            except:
                pass
        
        # 检查常见的自定义位置（这里可以扩展）
        # 由于自定义位置可能很多，我们只检查一些常见的
        common_custom = [".txt\\shell", ".py\\shell", ".js\\shell"]
        for custom_path in common_custom:
            try:
                key = winreg.OpenKey(
                    winreg.HKEY_CLASSES_ROOT,
                    f"{custom_path}\\{self.app_name}"
                )
                winreg.CloseKey(key)
                if custom_path not in locations:
                    locations.append(custom_path)
            except:
                pass
        
        return locations
    
    def setup_ui(self):
        """设置界面"""
        # 标题
        title_frame = tk.Frame(self.window, bg=self.manager.style.PRIMARY, height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        title_label = tk.Label(
            title_frame,
            text=f"编辑 {self.app_name} 的应用位置",
            font=self.manager.style.FONT_SUBTITLE,
            bg=self.manager.style.PRIMARY,
            fg='white'
        )
        title_label.pack(pady=15)
        
        # 主容器
        main_container = tk.Frame(self.window, bg=self.manager.style.BG_LIGHT)
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 位置选择区域
        location_frame = tk.Frame(main_container, bg=self.manager.style.BG_WHITE)
        location_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        
        # 标题
        tk.Label(
            location_frame,
            text="选择应用位置（可多选）",
            font=self.manager.style.FONT_NORMAL,
            bg=self.manager.style.BG_WHITE,
            fg=self.manager.style.TEXT_SECONDARY
        ).pack(anchor='w', padx=20, pady=(20, 10))
        
        # 滚动区域
        canvas_frame = tk.Frame(location_frame, bg=self.manager.style.BG_WHITE)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        canvas = tk.Canvas(
            canvas_frame,
            bg=self.manager.style.BG_WHITE,
            highlightthickness=0,
            height=200
        )
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.manager.style.BG_WHITE)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # 存储位置复选框的变量
        self.location_vars = {}
        
        # 创建预设位置的复选框
        for loc_name, loc_config in self.manager.LOCATIONS_CONFIG.items():
            var = tk.BooleanVar()
            # 如果当前位置存在，则选中
            if loc_name in self.current_locations:
                var.set(True)
            self.location_vars[loc_name] = var
            
            cb = tk.Checkbutton(
                scrollable_frame,
                text=f"{loc_name} - {loc_config['desc']}",
                variable=var,
                font=self.manager.style.FONT_SMALL,
                bg=self.manager.style.BG_WHITE,
                fg=self.manager.style.TEXT_PRIMARY,
                selectcolor=self.manager.style.BG_WHITE,
                activebackground=self.manager.style.BG_WHITE,
                anchor='w'
            )
            cb.pack(fill=tk.X, padx=5, pady=2)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # 自定义位置
        custom_frame = tk.Frame(location_frame, bg=self.manager.style.BG_WHITE)
        custom_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        tk.Label(
            custom_frame,
            text="自定义位置",
            font=self.manager.style.FONT_SMALL,
            bg=self.manager.style.BG_WHITE,
            fg=self.manager.style.TEXT_SECONDARY
        ).pack(anchor='w', pady=(0, 5))
        
        custom_input_frame = tk.Frame(custom_frame, bg=self.manager.style.BG_WHITE)
        custom_input_frame.pack(fill=tk.X)
        
        self.custom_location_var = tk.StringVar()
        self.custom_location_entry = ttk.Entry(
            custom_input_frame,
            textvariable=self.custom_location_var,
            font=self.manager.style.FONT_SMALL
        )
        self.custom_location_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        add_custom_btn = ttk.Button(
            custom_input_frame,
            text="添加",
            command=self.add_custom_location,
            width=8
        )
        add_custom_btn.pack(side=tk.LEFT)
        
        # 自定义位置列表
        self.custom_locations_list = []
        self.custom_locations_frame = tk.Frame(custom_frame, bg=self.manager.style.BG_WHITE)
        self.custom_locations_frame.pack(fill=tk.X, pady=(5, 0))
        
        # 显示当前存在的自定义位置
        for loc in self.current_locations:
            if loc not in self.manager.LOCATIONS_CONFIG:
                self.custom_locations_list.append(loc)
                self.add_custom_location_display(loc)
        
        # 按钮区域
        btn_frame = tk.Frame(main_container, bg=self.manager.style.BG_LIGHT)
        btn_frame.pack(fill=tk.X)
        
        cancel_btn = ttk.Button(
            btn_frame,
            text="取消",
            command=self.window.destroy,
            width=15
        )
        cancel_btn.pack(side=tk.RIGHT, padx=(10, 0))
        
        save_btn = ttk.Button(
            btn_frame,
            text="保存",
            command=self.save_changes,
            style='Primary.TButton',
            width=15
        )
        save_btn.pack(side=tk.RIGHT)
    
    def add_custom_location(self):
        """添加自定义位置"""
        custom_path = self.custom_location_var.get().strip()
        if not custom_path:
            messagebox.showwarning("提示", "请输入自定义位置路径！")
            return
        
        if custom_path in self.custom_locations_list:
            messagebox.showwarning("提示", "该位置已添加！")
            return
        
        self.custom_locations_list.append(custom_path)
        self.add_custom_location_display(custom_path)
        self.custom_location_var.set("")
    
    def add_custom_location_display(self, path: str):
        """添加自定义位置显示"""
        item_frame = tk.Frame(self.custom_locations_frame, bg=self.manager.style.BG_WHITE)
        item_frame.pack(fill=tk.X, pady=2)
        
        label = tk.Label(
            item_frame,
            text=path,
            font=self.manager.style.FONT_SMALL,
            bg=self.manager.style.BG_WHITE,
            fg=self.manager.style.TEXT_PRIMARY,
            anchor='w'
        )
        label.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        remove_btn = ttk.Button(
            item_frame,
            text="删除",
            command=lambda p=path, f=item_frame: self.remove_custom_location(p, f),
            width=6
        )
        remove_btn.pack(side=tk.RIGHT)
    
    def remove_custom_location(self, path: str, frame: tk.Frame):
        """移除自定义位置"""
        if path in self.custom_locations_list:
            self.custom_locations_list.remove(path)
        frame.destroy()
    
    def save_changes(self):
        """保存修改"""
        try:
            # 获取选中的位置
            selected_locations = []
            
            # 获取预设位置中选中的
            for loc_name, var in self.location_vars.items():
                if var.get():
                    selected_locations.append(loc_name)
            
            # 添加自定义位置
            selected_locations.extend(self.custom_locations_list)
            
            if not selected_locations:
                messagebox.showwarning("提示", "请至少选择一个应用位置！")
                return
            
            # 获取软件路径（从注册表中读取）
            app_path = self.get_app_path()
            if not app_path:
                messagebox.showerror("错误", "无法获取软件路径！")
                return
            
            # 先删除所有现有位置的注册表项
            reg_content_remove = "Windows Registry Editor Version 5.00\n\n"
            
            # 删除所有预设位置的注册表项
            for loc_name, loc_config in self.manager.LOCATIONS_CONFIG.items():
                reg_key = loc_config["key"]
                reg_content_remove += f"[-HKEY_CLASSES_ROOT\\{reg_key}\\{self.app_name}]\n"
            
            # 删除当前存在的自定义位置的注册表项
            for custom_loc in self.current_locations:
                if custom_loc not in self.manager.LOCATIONS_CONFIG:
                    custom_key = custom_loc.replace("\\", "\\\\")
                    reg_content_remove += f"[-HKEY_CLASSES_ROOT\\{custom_key}\\{self.app_name}]\n"
            
            reg_content_remove += "\n"
            
            # 生成新的注册表内容
            reg_content_add = self.manager.generate_registry_content(
                self.app_name, app_path, selected_locations
            )
            
            # 合并删除和添加的注册表内容
            reg_content = reg_content_remove + reg_content_add
            
            # 写入临时文件
            temp_reg = os.path.join(os.environ.get("TEMP", "."), f"{self.app_name}_edit.reg")
            with open(temp_reg, "w", encoding="utf-8") as f:
                f.write(reg_content)
            
            # 导入注册表
            result = subprocess.run(
                ["regedit", "/s", temp_reg],
                capture_output=True,
                text=True
            )
            
            # 清理临时文件
            try:
                os.remove(temp_reg)
            except:
                pass
            
            if result.returncode == 0:
                messagebox.showinfo("成功", f"{self.app_name} 的应用位置已更新！")
                self.manager.refresh_installed_list()
                self.window.destroy()
            else:
                messagebox.showerror("失败", "注册表操作失败，请以管理员身份运行此程序！")
        
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {str(e)}")
    
    def get_app_path(self):
        """从注册表中获取软件路径"""
        # 尝试从第一个存在的位置读取路径
        for loc_name in self.current_locations:
            if loc_name in self.manager.LOCATIONS_CONFIG:
                loc_config = self.manager.LOCATIONS_CONFIG[loc_name]
                reg_key = loc_config["key"]
                try:
                    key = winreg.OpenKey(
                        winreg.HKEY_CLASSES_ROOT,
                        f"{reg_key}\\{self.app_name}\\command"
                    )
                    command, _ = winreg.QueryValueEx(key, "")
                    winreg.CloseKey(key)
                    # 提取路径（移除引号和参数）
                    path = command.split('"')[1] if '"' in command else command.split()[0]
                    if os.path.exists(path):
                        return path
                except:
                    pass
        
        return None


def main():
    """主函数"""
    root = tk.Tk()
    app = ContextMenuManager(root)
    root.mainloop()


if __name__ == "__main__":
    main()
