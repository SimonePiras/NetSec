from scapy.all import PcapReader, Dot11, Dot11QoS

CCMP_HEADER_LENGTH = 8
LLC_SNAP_LENGTH = 8
IPV4_HEADER_LENGTH = 20
TCP_HEADER_LENGTH = 20

# calculate the offset of the encrypted payload in a CCMP frame
ENCRYPTED_PAYLOAD_OFFSET = LLC_SNAP_LENGTH + IPV4_HEADER_LENGTH + TCP_HEADER_LENGTH

PRE_ATTACK_PCAP = "NetSec/Lab03/Task2/pre-attack.pcap"
POST_ATTACK_PCAP = "NetSec/Lab03/Task2/post-attack.pcap"
KNOWN_PLAINTEXT = "NetSec/Lab03/Task2/expense-form.txt"

# XOR two byte strings
def xor_bytes(first, second):
    return bytes(a ^ b for a, b in zip(first, second))

# Read the CCMP header and encrypted payload from a packet
def read_ccmp(packet):
    dot11 = packet.getlayer(Dot11)

    if dot11 is None or dot11.type != 2:
        return None

    frame = bytes(dot11)

    dot11_header_length = 26 if dot11.haslayer(Dot11QoS) else 24
    ccmp_start = dot11_header_length

    ccmp_header = frame[ccmp_start : ccmp_start + CCMP_HEADER_LENGTH]

    if len(ccmp_header) != CCMP_HEADER_LENGTH:
        return None
    if not (ccmp_header[3] & 0x20):
        return None

    pn = ccmp_header[0] | ccmp_header[1] << 8 | ccmp_header[4] << 16 | ccmp_header[5] << 24 | ccmp_header[6] << 32 | ccmp_header[7] << 40

    ciphertext = frame[ccmp_start + CCMP_HEADER_LENGTH :]
    return pn, ciphertext

# read the pcap file and index the captured packets by their packet number (PN)
def index_capture(path):
    result = {}

    with PcapReader(path) as packets:
        for packet in packets:
            frame = read_ccmp(packet)
            if frame:
                pn, ciphertext = frame
                result.setdefault(pn, []).append(ciphertext)

    return result


def main():
    pre = index_capture(PRE_ATTACK_PCAP)
    post = index_capture(POST_ATTACK_PCAP)

    with open(KNOWN_PLAINTEXT, "rb") as file:
        p1 = file.read()

    # Compare the pre-attack and post-attack captures to find the same packet number (PN) 
    for pn in sorted(pre.keys() & post.keys()):
        for c1 in pre[pn]:
            for c2 in post[pn]:
                c1_payload = c1[ENCRYPTED_PAYLOAD_OFFSET:]
                c2_payload = c2[ENCRYPTED_PAYLOAD_OFFSET:]
                                
                # XOR the known plaintext with the XOR of the two encrypted payloads
                n = min(len(p1), len(c1_payload), len(c2_payload))
                p2 = xor_bytes(p1[:n], xor_bytes(c1_payload[:n], c2_payload[:n]))

                print(f"PN {pn}: n={n}")
                print(p2)


if __name__ == "__main__":
    main()
