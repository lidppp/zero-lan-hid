import socket
import psutil
import ipaddress

KEYBOARD = 1
MOUSE = 2

def get_broadcast_address():
    """
    自动获取本机的广播地址（取第一个非 127.0.0.1 的网卡）
    """
    addrs = psutil.net_if_addrs()
    for iface, addr_list in addrs.items():
        for addr in addr_list:
            if addr.family == socket.AF_INET and not addr.address.startswith("127."):
                ip = ipaddress.IPv4Interface(f"{addr.address}/{addr.netmask}")
                return str(ip.network.broadcast_address)
    return None


if __name__ == "__main__":
    print(get_broadcast_address());