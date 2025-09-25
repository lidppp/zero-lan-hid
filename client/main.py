import socket

from write import write_to_hid_interface

KEYBOARD = 1
MOUSE = 2
# HID gadget 设备文件
devEnum = {
    KEYBOARD: "/dev/hidg0",
    MOUSE: "/dev/hidg1"
}

dev_files = {k: open(v, "wb") for k, v in devEnum.items()}

def write_hid(device, data: bytes):
    """写 HID 报文到 gadget"""
    write_to_hid_interface(device, data)

def receiveBroadcast():
    address = ('', 10130)   # 监听所有网卡的 10130 端口
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.bind(address)
    print('Receiver started, waiting for broadcast...')
    try:
        while True:
            data, addr = s.recvfrom(1024)
            if not data:
                continue
            dev_type = data[0]   # 1=键盘，2=鼠标
            if dev_type not in dev_files:
                print(f"Unknown device type: {dev_type}")
                continue
            hid_report = data[1:]  # 剩下的就是 HID 原始报文
            write_hid(dev_files[dev_type], hid_report)
    except KeyboardInterrupt:
        print("Exiting...")
    finally:
        for f in dev_files.values():
            f.close()
        s.close()

if __name__ == '__main__':
    receiveBroadcast()

