import socket
import time

DRONE_IP   = "172.16.10.1"   # drone IP
DRONE_PORT = 8080            # <-- use the port from your capture

# create UDP socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# sock.setsockopt(socket.SOL_SOCKET, socket.SO_BINDTODEVICE, b"en0")

# IMPORTANT: bind once so source port stays stable
sock.bind(("172.16.10.178", 0))

sock.settimeout(2.0)

# packets observed in Wireshark
pkt1 = bytes.fromhex("0f ac 10 0a 01")
pkt2 = bytes.fromhex("42")

print("Sending packet 1:", pkt1.hex())
sock.sendto(pkt1, (DRONE_IP, DRONE_PORT))

time.sleep(0.01)  # ~10ms delay (important)

print("Sending packet 2:", pkt2.hex())
sock.sendto(pkt2, (DRONE_IP, DRONE_PORT))

# wait for response
try:
    data, addr = sock.recvfrom(4096)
    print(f"Received {len(data)} bytes from {addr}")
    print(data.hex())
except socket.timeout:
    print("No response from drone")

sock.close()
