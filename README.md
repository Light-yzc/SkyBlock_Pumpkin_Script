好的，这是一个更新后的版本，添加了Emoji并确保只有免责声明是中英双语，其余部分为中文。

---

# 🎃 自动南瓜机

## ⚠️ 免责声明 / Disclaimer

 此脚本仅用于技术分析和学习目的。用户承担使用此脚本所带来的所有风险。对于因使用此脚本而导致的任何后果（包括但不限于账户封禁），创作者概不负责。

This script is for technical analysis and educational purposes only. The user assumes all risks associated with its use. The creator is not responsible for any consequences, including but not limited to account suspension or bans.

---

## ℹ️ 脚本描述

这是一个基于Python的自动化脚本，用于游戏中的特定南瓜农场任务。它使用计算机视觉（ONNX模型）来识别目标，并模拟键盘和鼠标输入以自动执行操作。无注入，纯靠按键操作（~~admin想封你还是没办法~~）

---

## 📥 安装指南

1.  将此仓库克隆到您的本地计算机。
2.  使用 `requirements.txt` 文件安装所需的Python依赖包。
    ```bash
    pip install -r requirements.txt
    ```

---

## 🚀 使用方法

1.  **管理员权限：** 在执行脚本之前，请务必右键单击您的终端（CMD、PowerShell等）并选择 **“以管理员身份运行”**。
2.  进入脚本所在的目录。
3.  启动主脚本 `main.py`。
    ```bash
    python main.py
    ```
4.  脚本运行后，会有提示信息：
    *   按 **`F7`** 键 **启动** 自动化脚本。
    *   按 **`F8`** 键 **停止** 自动化脚本。
---

## ⚙️ 重要！使用前配置

在使用此脚本之前，您需要对您的游戏内花园布局进行一些简单的改造，否则脚本无法正常工作！

1.  **起始位置：** 脚本启动时，角色必须面朝南瓜脸的那一面。后续脚本要通过一个简单的UNet模型来校准鼠标准心，错误的朝向会导致校准失败。
    *   ![请确认面朝南瓜](img/image-1.png)

2.  **跳过第一列：** 请如下图所示，空出默认南瓜模板的第一列，脚本不会使用它。因为奇数列会导致最后回来很麻烦
    *   ![alt text](img/image-2.png)

3.  **用南瓜鞋把你速度调整为 `230` 左右**

4.  **花园改造：** 
* 请严格按照下面视频里的操作来修改你的花园布局。

---
## 🎥 视频教程

[点击查看：脚本使用教程](https://www.bilibili.com/video/BV1w4aAz5EJ1/)

---
PS:如果校准不好请用F1禁用MC的图标，可能会对识别有影响。