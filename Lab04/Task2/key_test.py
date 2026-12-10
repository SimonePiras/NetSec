import zlib

k = ["", ""]
op_codes = [f"{i:02X}" for i in range(256)]  
for el1 in op_codes:
    for el2 in op_codes:
        for i in range(2):
            op=[el1, el2]
            counter = ["3403", "3503"] 
            challenge = ["26017af0", "916399d6"]
            ef = [
                "05418440242c4a1f228c29",
                "064284f746cf6c930658f2",
            ]
            payload = bytes.fromhex(op[i] + counter[i] + challenge[i])
            crc_test = zlib.crc32(payload).to_bytes(4, "little").hex()
            test = op[i] + counter[i] + challenge[i] + crc_test
            k[i] = f"{int(test, 16) ^ int(ef[i], 16):0{len(test)}x}"
            print(f"[+] Test: {test}, CRC Test: {crc_test}, K: {k[i]} , i {i}")
        if k[0] == k[1]:
            print(f"[+] Found K: {k[0]} for op: {op}")
        
        

    """
    counter = ["3403", "3503", "3603", "3703", "3803", "3903", "3A03"]
    challenge = ["26017af0", "916399d6", "c8edfd93", "50ac606e", "9cc3868a", "9e94ef6c", "adba8d48"]
    ef = [
        "05418440242c4a1f228c29",
        "064284f746cf6c930658f2",
        "054384aec8ab29b5a26552",
        "064c84368936d4b75e949c",
        "054d84fae6d030273873b6",
        "064e84f8b1b9d60937a33f",
        "054f84cb9fdbf2602f927e",
    ]
    """