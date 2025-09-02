import time
import threading
import ctypes
from pynput.keyboard import Key, Controller as KeyboardController, Listener
from inference import *
import random
MOUSE_MOVE_FOR_90_DEGREE_TURN = -550  # 这是一个新的初始值，请务必自行校准

TURN_INTERVAL_SECONDS = 11
REFINE_ROTATE = 100
PUL = ctypes.POINTER(ctypes.c_ulong)
class KeyBdInput(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort),
                ("wScan", ctypes.c_ushort),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class HardwareInput(ctypes.Structure):
    _fields_ = [("uMsg", ctypes.c_ulong),
                ("wParamL", ctypes.c_short),
                ("wParamH", ctypes.c_ushort)]

class MouseInput(ctypes.Structure):
    _fields_ = [("dx", ctypes.c_long),
                ("dy", ctypes.c_long),
                ("mouseData", ctypes.c_ulong),
                ("dwFlags", ctypes.c_ulong),
                ("time", ctypes.c_ulong),
                ("dwExtraInfo", PUL)]

class Input_I(ctypes.Union):
    _fields_ = [("ki", KeyBdInput),
                ("mi", MouseInput),
                ("hi", HardwareInput)]

class Input(ctypes.Structure):
    _fields_ = [("type", ctypes.c_ulong),
                ("ii", Input_I)]

# 鼠标移动事件常量
INPUT_MOUSE = 0
MOUSEEVENTF_MOVE = 0x0001

def ease_in_out_quad(t):
    """一个简单的缓动函数，使移动开始和结束时更平滑"""
    return 2 * t * t if t < 0.5 else 1 - pow(-2 * t + 2, 2) / 2

def move_mouse_raw(dx, dy):
    """
    使用 Windows SendInput API 来移动鼠标 (相对位置)。
    这是在游戏中移动视角的更可靠方法。
    """
    extra = ctypes.c_ulong(0)
    ii_ = Input_I()
    ii_.mi = MouseInput(dx, dy, 0, MOUSEEVENTF_MOVE, 0, ctypes.pointer(extra))
    x = Input(ctypes.c_ulong(INPUT_MOUSE), ii_)
    ctypes.windll.user32.SendInput(1, ctypes.pointer(x), ctypes.sizeof(x))

def realistic_mouse_move(dx, dy, duration_seconds=0.1):
    """
    模拟一个更平滑、更人性化的鼠标移动。

    :param dx: 总的 X 轴移动距离
    :param dy: 总的 Y 轴移动距离
    :param duration_seconds: 完成移动所需的总时间
    """
    duration_seconds += random.uniform(0.05, 0.15)
    dy += random.uniform(-10, 10)
    steps = int(duration_seconds / 0.01)+1 # 每 10 毫秒移动一次
    if steps <= 0:
        steps = 1
        
    for i in range(steps):
        progress = (i + 1) / steps
        eased_progress = ease_in_out_quad(progress)
        
        # 计算当前步骤应该移动到的位置
        current_dx = int(dx * eased_progress)
        current_dy = int(dy * eased_progress)
        
        # 计算与上一步的增量
        last_eased_progress = ease_in_out_quad(i / steps)
        move_x = int(current_dx - dx * last_eased_progress)
        move_y = int(current_dy - dy * last_eased_progress)

        # 加入微小的随机抖动
        # move_x += random.randint(-1, 1)
        # move_y += random.randint(-1, 1)

        move_mouse_raw(move_x, move_y)
        time.sleep(0.01 + random.uniform(-0.005, 0.005)) # 每次移动后有微小的随机延迟


# --- 脚本核心逻辑 ---

keyboard = KeyboardController()
running = False
action_thread = None
def action_loop():
    global MOUSE_MOVE_FOR_90_DEGREE_TURN, running
    fail_time = 0
    # --- 新增：按键状态变量 ---
    w_pressed = False
    a_pressed = False
    d_pressed = False

    # 封装一下按键操作，避免重复代码并管理状态
    def press(key):
        nonlocal w_pressed, a_pressed, d_pressed
        if key == 'w' and not w_pressed:
            keyboard.press('w')
            w_pressed = True
        elif key == 'a' and not a_pressed:
            keyboard.press('a')
            a_pressed = True
        elif key == 'd' and not d_pressed:
            keyboard.press('d')
            d_pressed = True

    def release(key):
        nonlocal w_pressed, a_pressed, d_pressed
        if key == 'w' and w_pressed:
            keyboard.release('w')
            w_pressed = False
        elif key == 'a' and a_pressed:
            keyboard.release('a')
            a_pressed = False
        elif key == 'd' and d_pressed:
            keyboard.release('d')
            d_pressed = False

    # 确保脚本停止时所有按键都已释放
    def release_all():
        release('w')
        release('a')
        release('d')

    mouse = True
    is_end = False
    turn = 1
    tmp_time = 0.6
    last_turn_time = time.time()
    action_time = TURN_INTERVAL_SECONDS
    
    while running:
        if is_end:
            release_all() # 释放所有按键
            realistic_mouse_move(-570, 0)
            time.sleep(0.1)
            press('w') # 只按一次 w
            time.sleep(11+ random.uniform(-0.2, 0))
            is_end = False
            last_turn_time = time.time()
            realistic_mouse_move(-650, 0)
            turn = 1
        press('w')
        press('d')
        
        if mouse:
            ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0) # 模拟鼠标左键按下

        if time.time() - last_turn_time > action_time + random.uniform(-0.1, 0.1):
            ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0) # 模拟鼠标左键释放
            if turn == 18:
                turn = 0
                is_end = True
                continue
            if turn % 2 == 1:
                if action_time == tmp_time:
                    action_time = TURN_INTERVAL_SECONDS
                    mouse = True
                    realistic_mouse_move(-630, 0)
                    turn += 1
                else:
                    action_time = tmp_time
                    mouse = False
                    realistic_mouse_move(MOUSE_MOVE_FOR_90_DEGREE_TURN-80, 0)
                print(turn)
            else:
                if action_time == tmp_time:
                    action_time = TURN_INTERVAL_SECONDS
                    release_all() # 释放所有按键
                    mouse = True
                    ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)
                    realistic_mouse_move(600, 0)
                    time.sleep(0.2+random.uniform(-0.1, 0.1))
                    try:
                        dx = aim_and_get_dx() + 110
                        print(dx)
                        realistic_mouse_move(int(-dx), 0)
                    except:
                        print('没找到南瓜')
                        fail_time += 1
                        if fail_time >= 5:
                            print('意思被检测！脚本自动退出')
                            realistic_mouse_move(random.randint(10, 400), 0)
                            release('w') 
                            release('d') 
                            running = False
                    turn += 1
                    press('w') # 按下 w
                    ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)

                    # time.sleep(1+random.uniform(-0.3, 0.3))
                else:
                    action_time = tmp_time
                    mouse = False
                    realistic_mouse_move(-MOUSE_MOVE_FOR_90_DEGREE_TURN + 135, 0)
                    release('d') # 只释放 d
                    time.sleep(random.uniform(0.05, 0.15))
                    press('a')   # 按下 a
                print(turn)
            last_turn_time = time.time()

        time.sleep(0.01)

    # 循环结束后，确保所有按键和鼠标都已释放
    time.sleep(0.05)
    ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)
    release_all()
    print("动作循环已停止。")

def on_press(key):
    global running, action_thread
    try:
        if key == Key.f7 and not running:
            running = True
            print(f"脚本已启动。每 {TURN_INTERVAL_SECONDS} 秒转身一次。")
            action_thread = threading.Thread(target=action_loop)
            action_thread.start()
        elif key == Key.f8 and running:
            running = False
            print("脚本正在停止...")
    except AttributeError:
        pass

# --- 主程序入口 ---
print("脚本已就绪 (Windows API 版本)...")
print("重要提示：请务必以【管理员身份】运行此脚本！")
print("按 F7 启动 | 按 F8 停止 | 按 Esc 完全退出")

with Listener(on_press=on_press) as listener:
    listener.join()