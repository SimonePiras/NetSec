from scapy.all import PcapReader,Dot11, Dot11QoS



CCMP_HEADER_LENGTH = 8
TCP_PAYLOAD_OFFSET = 8 + 20 + 20  # LLC/SNAP + IPv4 + TCP

path1 = "NetSec/Lab03/Task2/pre-attack.pcap"
path2 = "NetSec/Lab03/Task2/post-attack.pcap"
path3 = "NetSec/Lab03/Task2/expense-form.txt"


def read_pcap(path):
    packets = []

    with PcapReader(path) as reader:
        for packet in reader:
            packets.append(packet)

    return packets


def read_pn(packet):
    dot11 = packet.getlayer(Dot11)

    if dot11 is None or dot11.type != 2:
        return None

    frame = bytes(dot11)

    header_length = get_dot11_header_length(dot11)
    ccmp_start = header_length

    if len(frame) < ccmp_start + CCMP_HEADER_LENGTH:
        return None

    ccmp_header = frame[ccmp_start:ccmp_start + CCMP_HEADER_LENGTH]

    # CCMP is present when the ExtIV bit is set in byte 3.
    if not (ccmp_header[3] & 0x20):
        return None

    pn = (
        ccmp_header[0]
        | (ccmp_header[1] << 8)
        | (ccmp_header[4] << 16)
        | (ccmp_header[5] << 24)
        | (ccmp_header[6] << 32)
        | (ccmp_header[7] << 40)
    )

    return pn

def get_dot11_header_length(dot11):
    length = 24

    if dot11.haslayer(Dot11QoS):
        length += 2

    # Four-address (both DS bits set)
    if int(dot11.FCfield) & 0x0300 == 0x0300:
        length += 6

    # HT control field
    if int(dot11.FCfield) & 0x8000:
        length += 4

    return length

def packets_by_pn(packets):
    result = {}

    for packet in packets:
        pn = read_pn(packet)

        if pn is not None:
            result.setdefault(pn, []).append(packet)

    return sorted(result.items())

def get_ciphertext(packet):
    dot11 = packet.getlayer(Dot11)
    if dot11 is None or dot11.type != 2:
        return None

    frame = bytes(dot11)
    header_length = get_dot11_header_length(dot11)
    ciphertext_start = header_length + CCMP_HEADER_LENGTH

    if len(frame) < ciphertext_start:
        return None

    return frame[ciphertext_start:]

def xor_bytes(first, second):
    length = min(len(first), len(second))
    return bytes(first[index] ^ second[index] for index in range(length))

def main():
    

    packets1 = read_pcap(path1)
    packets2 = read_pcap(path2)

    print(f"Pre-attack: {len(packets1)} packets")
    print(f"Post-attack: {len(packets2)} packets")
    
    pre_by_pn = dict(packets_by_pn(packets1))
    post_by_pn = dict(packets_by_pn(packets2))

    with open(path3, "rb") as plaintext_file:
        p1 = plaintext_file.read()

    common_pns = sorted(set(pre_by_pn) & set(post_by_pn))

    for pn in common_pns:
        for packet1 in pre_by_pn[pn]:
            c1 = get_ciphertext(packet1)

            for packet2 in post_by_pn[pn]:
                c2 = get_ciphertext(packet2)

                if c1 is None or c2 is None:
                    continue

                plaintext_offset = 48  # LLC/SNAP 8 + IPv4 20 + TCP 20

                c1_slice = c1[plaintext_offset:plaintext_offset + len(p1)]
                c2_slice = c2[plaintext_offset:plaintext_offset + len(p1)]
                p2 = xor_bytes(p1, xor_bytes(c1_slice, c2_slice))

                print(f"PN {pn}:")
                print(p2)


if __name__ == "__main__":
    main()