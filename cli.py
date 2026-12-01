from benchmarks import BENCHMARKS


def print_comparison(result, risc_ghz=2.0, cisc_ghz=1.5):
    r = result["risc"]
    c = result["cisc"]
    r_time_ns = r["cycles"] / risc_ghz
    c_time_ns = c["cycles"] / cisc_ghz
    speedup = c_time_ns / r_time_ns

    print("=" * 72)
    print(f"BENCHMARK: {result['name']}  |  VERIFIED: {result['verified_output']}")
    print("=" * 72)
    print(f"{'Metric':<30} | {'RISC (Pipelined)':<18} | {'CISC (Microcoded)':<18}")
    print("-" * 72)
    print(f"{'Static Code Size (Bytes)':<30} | {r['code_bytes']:<18} | {c['code_bytes']:<18}")
    print(f"{'Instructions Executed (IC)':<30} | {r['ic']:<18} | {c['ic']:<18}")
    print(f"{'Average CPI':<30} | {r['cpi']:<18} | {c['cpi']:<18}")
    print(f"{'Pipeline Stalls / Flushes':<30} | {r['stalls']:<18} | {c['stalls']:<18}")
    print(f"{'Total Clock Cycles':<30} | {r['cycles']:<18} | {c['cycles']:<18}")
    print(f"{'Data Memory Reads':<30} | {r['mem_reads']:<18} | {c['mem_reads']:<18}")
    print(f"{'Data Memory Writes':<30} | {r['mem_writes']:<18} | {c['mem_writes']:<18}")
    print(f"{'Exec Time (ns)':<30} | {r_time_ns:<18.2f} | {c_time_ns:<18.2f}")
    print("-" * 72)
    print(f"Speedup (RISC @ {risc_ghz}GHz over CISC @ {cisc_ghz}GHz): {speedup:.2f}x\n")


if __name__ == "__main__":
    for fn in BENCHMARKS.values():
        print_comparison(fn())
