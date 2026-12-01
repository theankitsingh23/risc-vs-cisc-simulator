from memory import Memory
from risc_cpu import RISCCPU
from cisc_cpu import CISCCPU


def run_array_sum(custom_arr=None):
    arr = custom_arr if custom_arr else [10, 20, 30, 40, 50, 60, 70, 80]
    expected = sum(arr)

    r_mem = Memory()
    for i, v in enumerate(arr):
        r_mem.write(i, v)
    r_mem.reset_counters()

    risc_prog = [
        ("MOVI", 1, 0),
        ("MOVI", 2, 0),
        ("MOVI", 3, len(arr)),
        ("LOAD", 4, 2, 0),
        ("ADD", 1, 1, 4),
        ("ADDI", 2, 2, 1),
        ("BNE", 2, 3, 3),
        ("STORE", 1, 0, 100),
    ]

    c_mem = Memory()
    for i, v in enumerate(arr):
        c_mem.write(i, v)
    c_mem.reset_counters()

    cisc_prog = [
        ("MOV_IMM", "AX", 0),
        ("MOV_IMM", "BX", 0),
        ("MOV_IMM", "CX", len(arr)),
        ("ADD_MEM", "AX", "BX", 0),
        ("INC", "BX"),
        ("LOOP", 3),
        ("MOV_MEM_R", 100, "AX"),
    ]

    r_res = RISCCPU(r_mem).run(risc_prog)
    c_res = CISCCPU(c_mem).run(cisc_prog)

    assert r_mem.data[100] == c_mem.data[100] == expected
    return {
        "name": f"Array Sum ({len(arr)} Elements)",
        "input_used": arr,
        "verified_output": f"Mem[100] = {expected}",
        "risc": r_res,
        "cisc": c_res,
        "risc_asm": risc_prog,
        "cisc_asm": cisc_prog,
    }


def run_dot_product(custom_arr=None):
    if custom_arr and len(custom_arr) >= 2:
        vec_a = custom_arr
        vec_b = [x + 1 for x in custom_arr]
    else:
        vec_a = [2, 4, 6, 8, 10, 12]
        vec_b = [3, 5, 7, 9, 11, 13]
    expected = sum(a * b for a, b in zip(vec_a, vec_b))

    r_mem = Memory()
    for i, v in enumerate(vec_a):
        r_mem.write(i, v)
    for i, v in enumerate(vec_b):
        r_mem.write(50 + i, v)
    r_mem.reset_counters()

    risc_prog = [
        ("MOVI", 1, 0),
        ("MOVI", 2, 0),
        ("MOVI", 3, len(vec_a)),
        ("LOAD", 4, 2, 0),
        ("LOAD", 5, 2, 50),
        ("MUL", 6, 4, 5),
        ("ADD", 1, 1, 6),
        ("ADDI", 2, 2, 1),
        ("BNE", 2, 3, 3),
        ("STORE", 1, 0, 150),
    ]

    c_mem = Memory()
    for i, v in enumerate(vec_a):
        c_mem.write(i, v)
    for i, v in enumerate(vec_b):
        c_mem.write(50 + i, v)
    c_mem.reset_counters()

    cisc_prog = [
        ("MOV_IMM", "AX", 0),
        ("MOV_IMM", "BX", 0),
        ("MOV_IMM", "CX", len(vec_a)),
        ("MUL_MEM", "AX", "BX", 0, "BX", 50),
        ("INC", "BX"),
        ("LOOP", 3),
        ("MOV_MEM_R", 150, "AX"),
    ]

    r_res = RISCCPU(r_mem).run(risc_prog)
    c_res = CISCCPU(c_mem).run(cisc_prog)

    assert r_mem.data[150] == c_mem.data[150] == expected
    return {
        "name": f"Dot Product ({len(vec_a)} Pairs)",
        "input_used": f"A={vec_a}, B={vec_b}",
        "verified_output": f"Mem[150] = {expected}",
        "risc": r_res,
        "cisc": c_res,
        "risc_asm": risc_prog,
        "cisc_asm": cisc_prog,
    }


def run_bubble_sort(custom_arr=None):
    arr = custom_arr if (custom_arr and len(custom_arr) >= 2) else [42, 15, 8, 23, 4, 16]
    n = len(arr)
    expected = sorted(arr)

    r_mem = Memory()
    for i, v in enumerate(arr):
        r_mem.write(i, v)
    r_mem.reset_counters()

    risc_prog = [
        ("MOVI", 1, n - 1),
        ("MOVI", 2, 0),
        ("LOAD", 3, 2, 0),
        ("LOAD", 4, 2, 1),
        ("BLE", 3, 4, 7),
        ("STORE", 4, 2, 0),
        ("STORE", 3, 2, 1),
        ("ADDI", 2, 2, 1),
        ("BNE", 2, 1, 2),
        ("ADDI", 1, 1, -1),
        ("BGT", 1, 0, 1),
    ]

    c_mem = Memory()
    for i, v in enumerate(arr):
        c_mem.write(i, v)
    c_mem.reset_counters()

    cisc_prog = [
        ("MOV_IMM", "DX", n - 1),
        ("MOV_IMM", "BX", 0),
        ("MOV_REG", "CX", "DX"),
        ("CMP_SWAP", "BX"),
        ("INC", "BX"),
        ("LOOP", 3),
        ("DEC", "DX"),
        ("JNZ", "DX", 1),
    ]

    r_res = RISCCPU(r_mem).run(risc_prog)
    c_res = CISCCPU(c_mem).run(cisc_prog)

    assert r_mem.data[:n] == c_mem.data[:n] == expected
    return {
        "name": f"Bubble Sort ({n} Elements)",
        "input_used": arr,
        "verified_output": f"Sorted = {expected}",
        "risc": r_res,
        "cisc": c_res,
        "risc_asm": risc_prog,
        "cisc_asm": cisc_prog,
    }


BENCHMARKS = {
    "Array Sum (Balanced)": run_array_sum,
    "Dot Product (Compute-Heavy)": run_dot_product,
    "Bubble Sort (Branch-Heavy)": run_bubble_sort,
}
