import socket
import struct

def send_cmd(sock, cmd_parts):
    # Serializing: [nstr] + [len1, str1] + [len2, str2] ...
    payload = struct.pack("I", len(cmd_parts))
    for part in cmd_parts:
        encoded = part.encode('utf-8')
        payload += struct.pack("I", len(encoded))
        payload += encoded
    
    # Message header: [len_of_payload]
    header = struct.pack("I", len(payload))
    sock.sendall(header + payload)

    # Read response
    resp_len = struct.unpack("I", sock.recv(4))[0]
    print(f"Response size: {resp_len} bytes")
    print(f"Response data: {sock.recv(resp_len)}")

# Connect
s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
s.connect(("127.0.0.1", 1234))

# Test SET
print("Testing SET...")
send_cmd(s, ["set", "mykey", "myvalue"])

# Test GET
print("Testing GET...")
send_cmd(s, ["get", "mykey"])