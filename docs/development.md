# 开发与构建

## Windows免安装版

v0.5.1使用64位Python 3.12和PyInstaller 6.22.3构建。在项目根目录执行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e . pyinstaller==6.22.3
.\.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm packaging/portable.spec
```

完整程序位于`dist\MiHome-Windows`。发布时随程序附上项目许可证、README和依赖许可文件。请使用干净的源码目录，不要打包本地账号、设置、日志或设备缓存。

## 测试

在开发环境运行以下PowerShell命令。每个测试在独立进程中执行，遇到失败时停止。

```powershell
Get-ChildItem tests -Filter '*_test.py' | ForEach-Object {
    & .\.venv\Scripts\python.exe -m "tests.$($_.BaseName)"
    if ($LASTEXITCODE) { throw $_.Name }
}
```

## 使用Nuitka构建

项目还保留了[Nuitka](https://nuitka.net/)构建脚本，可将程序和依赖编译到独立目录。

### 前置条件

| 工具 | 版本 | 说明 |
|------|------|------|
| Python | >= 3.10 | 需加入系统 PATH，构建脚本会自动创建 venv |
| C 编译器 | **MSVC（VS Build Tools / VS Community）** | 必须与 **Windows SDK** 一起装，见下 |
| 项目路径 | **纯 ASCII** | 路径含中文会导致构建失败，见下 |

**① 装 MSVC + Windows SDK（必须两个都装）**

打开 **Visual Studio Installer** → 修改已装的 VS：

- 「工作负载」标签 → 勾 **使用 C++ 的桌面开发**（会连带 Windows SDK）；
- 或「单个组件」标签 → 搜 `Windows SDK` → 勾 **Windows 11 SDK (10.0.26100.0)**
  （有 10.0.22621.0 也可以）。

> 只装 MSVC 不装 SDK 时，`cl.exe` 存在、vcvars 也能"激活成功"，但编译阶段
> 必然失败。构建脚本会**提前检查 SDK 并明确报错**。

**② 项目路径必须是纯英文**

Nuitka 依赖的 `depends.exe` 不支持非 ASCII 路径（会把中文写成 `0x04` 占位
字节），构建会在依赖扫描阶段崩掉。项目目录请放在纯英文路径下，
例如 `E:\Projects\MiHome-Windows`。构建脚本会先检查路径并提示。

### 一键构建

```powershell
cd MiHome-Windows

.\build.ps1
```

脚本会创建虚拟环境、安装依赖并调用MSVC编译。输出目录为`dist\`，需连同依赖文件一起分发。构建完成后，脚本会检查是否混入登录凭据或设备数据。资源清单和打包参数见`build.ps1`，也可以双击`build_msvc.bat`启动构建。

## 项目结构

```
app/
├── core/                       # 核心层
│   ├── categories.py           # 设备分类与分组顺序
│   ├── service.py              # mijiaAPI 适配层，全项目唯一 import mijiaAPI 的模块
│   ├── jobs.py                 # 串行任务队列，所有米家网络调用的后台通道
│   ├── models.py               # 数据模型
│   ├── _json_store.py          # JSON 持久化公共基础（数据目录/迁移/原子写）
│   ├── cache.py                # 设备缓存
│   ├── settings_store.py       # 应用设置持久化（含开机自启动注册表）
│   ├── tray_store.py           # 托盘配置持久化
│   ├── workbench_store.py      # 工作台配置持久化
│   ├── board_store.py          # 桌面挂件配置持久化（设备/列数/透明度/几何）
│   ├── schedule_store.py       # 定时开关规则持久化
│   ├── scheduler.py            # 定时判定（纯逻辑：到点/错过，不依赖 Qt）
│   ├── name_override_store.py  # 自定义设备名称持久化
│   ├── name_store.py           # 产品页中文商品名缓存
│   ├── spec_zh.py              # 属性/动作名中文兜底表
│   ├── icon_store.py           # 设备图标 URL 与图片缓存
│   ├── net_guard.py            # 全局网络超时兜底
│   └── restart.py              # 应用自重启（缩放等设置需重启生效时一键重启）
├── diagnostics.py              # 源码模式控制台输出与崩溃堆栈落盘
├── ui/                         # 界面层
│   ├── main_window.py          # 主窗口（无边框标题栏）
│   ├── tray/                   # 系统托盘
│   │   ├── quick_window.py     #   快捷控制面板（单列/双列卡片）
│   │   ├── audio_bar.py        #   音响控制栏
│   │   ├── controller.py       #   托盘控制器
│   │   └── manager_dialog.py   #   托盘项目管理对话框
│   ├── device_card.py          # 设备卡片组件（名称两行省略、电源钮）
│   ├── device_dialog.py        # 设备详情对话框
│   ├── rename_dialog.py        # 修改设备名称对话框
│   ├── metrics_pick_dialog.py  # 卡片外显值选择对话框（最多两项数值属性）
│   ├── room_order_dialog.py    # 顶部标签排序与默认标签设置
│   ├── room_filter.py          # 房间筛选下拉（带家庭名前缀）
│   ├── check_box.py            # 自绘复选框（主题色方块 + 对勾）
│   ├── status_panel.py         # 环境状态明细面板（温湿度/开启设备/耗材）
│   ├── scene_card.py           # 场景卡片组件
│   ├── workbench_panel.py      # 工作台面板（属性/动作）
│   ├── workbench_item.py       # 工作台属性/动作项
│   ├── widgets_board.py        # 桌面挂件窗口（常驻置顶/拖动/透明度/折叠横条）
│   ├── board_manager.py        # 桌面挂件管理对话框（设备/场景分页勾选 + 外观设置）
│   ├── schedule_dialog.py      # 定时任务对话框（按设备配时间与开/关）
│   ├── prop_widgets.py         # 属性控件（开关、滑块、下拉框）
│   ├── power_button.py         # 三态电源按钮（卡片/托盘/详情共用）
│   ├── overlay_dialog.py       # 遮罩对话框基类（详情/设置/抽屉共用）
│   ├── about_dialog.py         # 关于对话框（版本信息、项目与许可）
│   ├── settings_dialog.py      # 设置对话框（主题界面/应用功能双分类）
│   ├── voice_fab.py            # 语音悬浮球
│   ├── toast.py                # 轻量通知浮层
│   ├── tooltip.py              # 全局自绘工具提示（跟随应用主题）
│   ├── smooth_scroll.py        # 全局滚轮缓动滚动
│   ├── login_dialog.py         # 扫码登录对话框
│   ├── add_drawer.py           # 设备添加抽屉
│   ├── typewriter.py           # 打字机效果组件
│   ├── si_theme.py             # 主题中枢（深/浅调色板 + 全局 QSS 生成）
│   ├── theme_service.py        # 主题编排（跟随系统/浅色/深色）
│   ├── restart.py              # 应用自重启
│   ├── icon.ico / icon.png     # 应用图标
│   └── tray_icon.png / tray_icon_light.png  # 托盘图标
├── siui/                       # 内置 SiliconUI 组件库（GPL-3.0）
│   ├── components/             # UI 组件
│   ├── core/                   # 核心工具
│   └── gui/                    # 图形工具
└── __init__.py                 # 版本号 + 工具函数

tests/
├── smoke_test.py               # 上游升级后的接口兼容性自检
├── theme_test.py               # 主题切换回归（离屏像素断言）
├── board_test.py               # 桌面挂件回归（离屏渲染/收起/透明度/管理对话框）
├── category_test.py            # 分类布局与房间温湿度刷新
├── home_test.py                # 默认家庭与设备归属
├── curtain_test.py             # 窗帘开度与电机指令
├── latency_test.py             # 开关响应速度回归（队列优先级/单次写/乐观回滚）
├── race_test.py                # 开关状态回弹回归（过期轮询不得覆盖本地操作）
├── schedule_test.py            # 定时开关回归（到点/错过/停用/界面接线）
├── audio_test.py               # 托盘音响栏回归（音箱下拉/独立偏好/音量渲染）
├── dispatch_test.py            # 任务队列优先级与投递顺序回归
└── subdevice_test.py           # 多键面板虚拟子设备的通道映射回归

tools/
└── diag_switch.py              # 只读诊断：打印云端对多键面板各 did/siid 的原始返回

run.py                          # 程序入口
start.bat                       # Windows 一键运行（双击运行）
build_msvc.bat                  # Windows 一键构建（双击运行，转发 build.ps1）
build.ps1                       # PowerShell 构建脚本（Nuitka 参数唯一来源）
pyproject.toml                  # 项目配置
LICENSE                         # GPL-3.0 许可证
```

## 依赖说明

| 包名 | 版本 | 用途 |
|------|------|------|
| mijiaAPI | >=5,<6 | 米家 API 封装 |
| PySide6 | >=6.7 | Qt6 绑定 |
| qrcode | >=8 | 登录二维码生成 |
| qtawesome | >=1.4 | Material Design 图标 |
| numpy | - | SiliconUI 动画插值 |
| typing_extensions | - | SiliconUI 在 Python 3.10 下所需的类型别名 |

## 排查问题

出问题时先看日志：

- `debug.log`：结构化日志（源码模式在项目根，构建版在 `%LOCALAPPDATA%\MiHome-Windows\`），
  记录应用内捕获到的异常、后台任务失败与云端错误码。
- `app.log`：**仅源码模式**，把控制台原始输出与崩溃堆栈一并写入。程序崩溃时控制台窗口
  会随进程一起消失，事后只能靠这个文件——它同时接管了 Qt 的 C++ 层警告与段错误堆栈，
  每次启动会写一条 `===== 时间 启动 =====` 分隔线，方便区分是第几次运行。

云端返回的原始错误码可用诊断脚本查看：

```powershell
.venv\Scripts\python.exe -X utf8 -m tools.diag_switch
```

常见提示说明：

- 设备名显示为英文：多出现在国际版设备，程序会依次尝试规格里的中文名、产品页商品名；
  都不存在时保持云端原名，可用详情页的自定义名称覆盖。
- 详情页提示「该设备无公开的功能规格」：仅蓝牙类产品在云端没有下发规格，无法提供
  控制面板。这类设备仍可正常显示与改名，不影响其它功能。
- `开关状态读取失败 ... code=-704002000`：规格声明了开关属性但设备实际不支持，
  属于常态，这类记录按调试级别输出，不会出现在 `debug.log` 里。
