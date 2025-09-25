import socket
import util

address = (util.get_broadcast_address(), 10130)   # 广播地址和端口
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

def sendBroadcast(message, _addr=address):
    s.sendto(message, _addr)

