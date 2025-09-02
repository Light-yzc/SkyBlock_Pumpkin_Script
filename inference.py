import numpy as np
from PIL import Image
import albumentations as A
import pygetwindow as gw
import mss 
import onnxruntime 
import cv2  
INPUT_MOUSE = 0

# --- 配置 ---
grab_region = {}
IMG_HEIGHT = 256
IMG_WIDTH = 256

def get_active_window_size():
    """
    获取当前活动窗口的标题、位置和尺寸。
    如果获取失败，返回 None。
    """
    global grab_region
    try:
        active_window = gw.getActiveWindow()
        if active_window:
            window_info = {
                "left": active_window.left,
                "top": active_window.top,
                "width": active_window.width,
                "height": active_window.height
            }
            grab_region = {
                "left": window_info["left"],
                "top": window_info["top"],
                "width": window_info["width"],
                "height": window_info["height"]
            }
    
            return window_info
        else:
            print("没有活动的窗口。")
            return None
    except Exception as e:
        print(f"获取活动窗口信息失败: {e}")
        print("在某些Linux桌面环境或安全沙箱中，此功能可能受限。")
        return None


def sigmoid(x):
    return 1 / (1 + np.exp(-x))

def capture_primary_monitor_pil():
    """使用 mss 截取主显示器，返回一个Pillow Image对象。"""
    global grab_region
    get_active_window_size()
    try:
        with mss.mss() as sct:
            if grab_region:
                sct_img = sct.grab(grab_region)
                img_np = np.array(sct_img)
                img_rgb = cv2.cvtColor(img_np, cv2.COLOR_BGRA2RGB)
                return Image.fromarray(img_rgb)
    except Exception as e:
        print(f"MSS截图时发生错误: {e}")
        return None
    
def find_target_on_mask(mask):
    """在二值掩码上找到目标点 (左侧边界的垂直中点)"""
    # 找到所有白色像素(南瓜)的坐标
    y_coords, x_coords = np.where(mask == 1)
    percentage = np.sum(mask == 1) / mask.size
    if percentage < 0.025:
        print("mask太小，此次结果不采用")
        return None
    if len(y_coords) == 0:
        return None # 没有找到南瓜

    # 计算南瓜的垂直中心线
    y_min, y_max = np.min(y_coords), np.max(y_coords)
    target_y = (y_min + y_max) // 2

    # 找到在垂直中心线上的所有南瓜像素
    row_pixels = np.where(mask[target_y, :] == 1)[0]
    if len(row_pixels) == 0:
        return None # 该行没有南瓜像素

    # 目标x坐标就是这一行最左边的南瓜像素
    target_x = np.min(row_pixels)
    
    return (target_x, target_y)


def aim_and_get_dx():    
    full_screenshot = capture_primary_monitor_pil()
    if full_screenshot is None:
        print("截图失败！")
        return
    window_width, window_height = full_screenshot.size
    print(f"游戏窗口尺寸: {window_width}x{window_height}")
    side_length = min(window_width, window_height)
    crop_left = (window_width - side_length) / 2
    crop_top = (window_height - side_length) / 2
    crop_box = (crop_left, crop_top, crop_left + side_length, crop_top + side_length)
    center_square_img = full_screenshot.crop(crop_box)
    image_np = np.array(center_square_img)
    augmentations = predict_transform(image=image_np)
    img_np  = np.transpose(augmentations['image'], (2, 0, 1))
    img_np = img_np.reshape(1, *img_np.shape)
    input_name = session.get_inputs()[0].name
    out_put = session.run(
        ['last_hidden_state'],
        {input_name : img_np}
    )
    out_put = out_put[0].reshape(256, 256)
    out_put_prob = sigmoid(out_put)
    mask = (out_put_prob > 0.8)
    # plt.imshow(mask, cmap='gray',vmin=0, vmax=1)
    # plt.show()
    target_mask_coords = find_target_on_mask(mask)
    if target_mask_coords is None:
        print("未在画面中找到南瓜！")
        return
        
    x_mask, y_mask = target_mask_coords
    print(f"在 {IMG_WIDTH}x{IMG_HEIGHT} 掩码上找到目标点: ({x_mask}, {y_mask})")
    scale_factor = side_length / IMG_WIDTH
    x_in_square = x_mask * scale_factor
    y_in_square = y_mask * scale_factor
    final_x = int(x_in_square + crop_left); final_y = int(y_in_square + crop_top)
    dx = grab_region['width'] / 2 - final_x
    return dx

print("正在加载模型...")
session = onnxruntime.InferenceSession('Pumpkin_Unet.onnx')
predict_transform = A.Compose([
    A.Resize(height=IMG_HEIGHT, width=IMG_WIDTH),
    A.Normalize(mean=[0,0,0], std=[1,1,1], max_pixel_value=255.0),
    # ToTensorV2(),
])

print("-" * 30)
print("模型加载完毕，脚本已就绪。")
print("重要提示：请以管理员身份运行此脚本！")
print("-" * 30)
