import time
import threading
from sender import sendBroadcast, s
from util import KEYBOARD, MOUSE
import pywinusb.hid as hid

# ------------------------------
# 鼠标限流设置
# ------------------------------
MOUSE_SEND_HZ = 500  # 限流到 500 Hz
MOUSE_SEND_INTERVAL = 1 / MOUSE_SEND_HZ

mouse_accum = {
    "buttons": 0,
    "dx": 0,
    "dy": 0,
    "wheel": 0
}
mouse_lock = threading.Lock()


# ------------------------------
# 广播函数
# ------------------------------
def send_hid_report(data, devType):
    sendBroadcast(bytes([devType]) + bytes(data))


# ------------------------------
# 键盘处理（直接发送）
# ------------------------------
def sample_keyboard_handler(data):
    send_hid_report(data, KEYBOARD)


# ------------------------------
# 鼠标处理（累积）
# ------------------------------
def sample_mouse_handler(data):
    with mouse_lock:
        mouse_accum["buttons"] |= data[0]
        mouse_accum["dx"] += int.from_bytes([data[1]], "little", signed=True)
        mouse_accum["dy"] += int.from_bytes([data[2]], "little", signed=True)
        if len(data) > 3:
            mouse_accum["wheel"] += int.from_bytes([data[3]], "little", signed=True)


# ------------------------------
# 鼠标限流广播线程
# ------------------------------
def mouse_broadcast_loop():
    while True:
        time.sleep(MOUSE_SEND_INTERVAL)
        with mouse_lock:
            if mouse_accum["dx"] != 0 or mouse_accum["dy"] != 0 or mouse_accum["buttons"] != 0 or mouse_accum["wheel"] != 0:
                msg = bytes([MOUSE]) + bytes([mouse_accum["buttons"],
                                              mouse_accum["dx"] & 0xFF,
                                              mouse_accum["dy"] & 0xFF,
                                              mouse_accum["wheel"] & 0xFF])
                sendBroadcast(msg)
                mouse_accum["dx"] = 0
                mouse_accum["dy"] = 0
                mouse_accum["buttons"] = 0
                mouse_accum["wheel"] = 0


# ------------------------------
# 打开 HID 设备
# ------------------------------
keyboards = hid.HidDeviceFilter(usage_page=0x01, usage_id=0x06).get_devices()
for k in keyboards:
    k.open()
    k.set_raw_data_handler(sample_keyboard_handler)

mice = hid.HidDeviceFilter(usage_page=0x01, usage_id=0x02).get_devices()
for m in mice:
    m.open()
    m.set_raw_data_handler(sample_mouse_handler)

# 启动鼠标限流广播线程
threading.Thread(target=mouse_broadcast_loop, daemon=True).start()

# ------------------------------
# 阻塞主线程
# ------------------------------
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("exit...")
finally:
    for k in keyboards + mice:
        k.close()
    s.close()
