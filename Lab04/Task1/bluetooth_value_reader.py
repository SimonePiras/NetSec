from scapy.all import PcapReader


# Read Bluetooth LE values from a packet
def read_bluetooth_value(packet):
    if not packet.haslayer("BTLE"):
        return None

    btle_layer = packet.getlayer("BTLE")
    value = btle_layer.getfieldval("value")

    if value is None:
        return None

    return value


def main():
    pcap_path = "NetSec/Lab04/Task1/ENV-MeetingRoom_Values.pcap"
    fragments = {}

    # read packets from the pcap file and extract Bluetooth LE values
    with PcapReader(pcap_path) as packets:
        for packet in packets:
            data = read_bluetooth_value(packet)
            if data is None or len(data) < 2:
                continue
            # Extract the sequence number and payload from the data
            seq = int.from_bytes(data[:2], byteorder="little")
            fragments.setdefault(seq, data[2:])

    # Reconstruct the original message by concatenating the payloads in order of their sequence numbers
    message = b"".join(payload for _, payload in sorted(fragments.items()))
    print(message.decode("utf-8", errors="replace"))


if __name__ == "__main__":
    main()
