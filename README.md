# MiHome-Windows

在Windows桌面查看和控制米家设备。用米家APP扫码登录后，可以按家庭和房间查看设备、执行场景，也可以把常用操作放到系统托盘或桌面挂件里。

[下载Windows免安装版](https://github.com/tjq99tjq/MiHome-Windows/releases/latest) · [版本记录](https://github.com/tjq99tjq/MiHome-Windows/releases) · [开发与构建](docs/development.md)

## 快速开始

1. 在发布页的Assets中下载文件名包含`windows-x64`的ZIP压缩包。普通用户无需下载Source code或安装Python。
2. 将压缩包完整解压到固定目录，保留`_internal`文件夹，双击`MiHome-Windows.exe`。
3. 首次使用时，打开手机米家APP扫码确认登录。登录后在左上角选择家庭，再选择房间。

这是第三方桌面客户端。不同型号开放的控制功能有所不同，设备详情以米家提供的规格为准。

## 主要功能

| 功能 | 使用方式 |
| --- | --- |
| 家庭与房间 | 在“设置 → 应用功能 → 默认家庭”选择启动时打开的家庭。房间标签支持排序和设置默认页。 |
| 设备视图 | 在“平铺”和“分类”之间切换。分类视图按灯光、风扇、空调、窗帘等分组，并记住上次选择。 |
| 设备控制 | 点击卡片上的按钮快速开关，点击卡片进入详情，可调整亮度、温度等属性。支持多键开关分路控制。 |
| 窗帘 | 已适配的小米窗帘电机（`xiaomi.curtain.acn012`）按实际开度显示全开、全关或百分比，点击圆形图标控制开合。 |
| 房间概览 | 查看温度、湿度、开启设备数和耗材提醒。温湿度来自同一台在线温湿度计，优先使用米家智能温湿度计3。 |
| 场景与定时 | 一键执行米家APP中创建的手动场景。电脑端定时开关需要程序保持运行，最小化到托盘即可。 |
| 托盘与挂件 | 单击托盘图标打开快捷面板，双击返回主窗口。桌面挂件可单独选择设备和场景。 |
| 小爱音箱 | 输入文字指令发送给指定的在线音箱，支持音乐播放控制。 |
| 个性化 | 支持本地改名、卡片读数、深浅主题、主题色和界面缩放。可在免安装版中开启登录Windows后自动启动。 |

## 数据与升级

程序不自动检查或安装更新。升级时先从托盘退出程序，再将新版完整解压到新目录。如果更换了程序路径，请重新设置快捷方式和开机启动。

| 数据 | 默认位置 |
| --- | --- |
| 免安装版的设置、设备缓存和日志 | `%LOCALAPPDATA%\MiHome-Windows\` |
| 源码版的设置、设备缓存和日志 | 项目根目录，可通过`MIHOME_DATA_DIR`指定其他位置 |
| 米家登录凭据 | `%USERPROFILE%\.config\mijia-api\auth.json` |

删除程序目录不会清除登录凭据。请勿上传认证文件、设备缓存或未经脱敏的日志。

## 从源码运行

需要Python 3.10或更高版本和Git。在PowerShell中执行以下命令，首次启动会创建虚拟环境并安装依赖。

```powershell
git clone https://github.com/tjq99tjq/MiHome-Windows.git
cd MiHome-Windows
.\start.bat
```

构建方法、测试命令和常见问题见[开发文档](docs/development.md)。

## 许可与致谢

本项目基于huanyuejue的MiHome-Windows 0.5.0继续开发，按[GPL-3.0-or-later](LICENSE)发布。感谢原作者和所有贡献者。

- [mijiaAPI](https://github.com/Do1e/mijia-api)提供米家设备接口。
- [PySide6-SiliconUI](https://github.com/H1DDENADM1N/PySide6-SiliconUI)提供界面组件，许可见[组件许可证](app/siui/LICENSE)。
