import socket
import threading

import zlib

bind_ip = "0.0.0.0"
bind_port = 9101

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((bind_ip, bind_port))

server.listen(10)
server.settimeout(1.0)

print(f"[+] Listening on port {bind_ip} : {bind_port}")
dictionary = {}

commands = ["NOTIFY"]

val = 0xFE00
val2 = 0x00
def handle_client(client_socket):
    try:
        partial_data = ""
        while True:

            data = client_socket.recv(1024)

            # Client disconnected
            if not data:
                break

            data = data.decode()
            partial_data += data
            print(f"[+] Received data: {data.strip()}")

            if "\n" in partial_data:

                data = partial_data.strip().split("\n")
                partial_data = ""
                for command in data:
                    if command.split(" ")[0] in commands:

                        if command.startswith("NOTIFY"):
                            global val, val2
                            handle = "0x0043"
                            op = "FE"#val2.to_bytes(1, "little").hex()
                            val2 += 1
                            counter = val.to_bytes(2, "little").hex()
                            val += 1
                            challenge = command.split(" ")[2]

                            payload = bytes.fromhex(op + counter + challenge)
                            crc = zlib.crc32(payload).to_bytes(4, "little").hex()
                            print(f"[+] CRC: {crc}")
                            
                            k = "f87787662556baadc13cc8"

                            frame = op + counter + challenge + crc
                            frame = f"{int(frame, 16) ^ int(k, 16):0{len(frame)}x}"

                            # WRITE 0x<command handle> <frame, 22 hex digits>
                            # WRITE 0x<command handle> <op 1, counter 2, challenge 4, CRC-32 4>
                            response = f"WRITE {handle} {frame}"
                    else:
                        response = "ERR"

                    print(f"[+] Sending response: {response.strip()}")
                    response += "\n"
                    client_socket.send(response.encode())

    finally:
        client_socket.close()
        print("[+] Client connection closed.\n")




try:
    while True:
        try:
            client, addr = server.accept()
        except socket.timeout:
            continue

        print(f"[+] Accepted connection from: {addr[0]}:{addr[1]}")
        threading.Thread(target=handle_client, args=(client,), daemon=True).start()

except KeyboardInterrupt:
    print("\n[+] Shutting down the server.")
finally:
    server.close()
