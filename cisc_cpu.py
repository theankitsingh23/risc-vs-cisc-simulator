class CISCCPU:
    """
    Classical Microcoded CISC Core (x86 / VAX style):
    - 4 General Purpose Registers (AX, BX, CX, DX)
    - Variable-length instructions (2 to 6 bytes)
    - Direct memory-to-register and memory-to-memory operations
    - Multi-cycle microcoded execution (non-pipelined)
    """

    ISA_SPECS = {
        "MOV_IMM": (2, 3),
        "MOV_REG": (2, 2),
        "ADD_MEM": (6, 5),
        "MUL_MEM": (9, 6),
        "MOV_MEM_R": (5, 5),
        "INC": (2, 2),
        "DEC": (2, 2),
        "LOOP": (4, 2),
        "CMP_SWAP": (10, 6),
        "JNZ": (3, 2),
    }

    def __init__(self, memory):
        self.mem = memory
        self.regs = {"AX": 0, "BX": 0, "CX": 0, "DX": 0}
        self.pc = 0
        self.ic = 0
        self.cycles = 0
        self.trace = []

    def run(self, program):
        if not program:
            return {}

        self.trace = ["[INIT] Microcoded Multi-Cycle Execution"]

        while self.pc < len(program):
            inst = program[self.pc]
            op = inst[0]
            curr_pc = self.pc
            cost, byte_len = self.ISA_SPECS[op]
            self.ic += 1
            self.cycles += cost

            if op == "MOV_IMM":
                _, reg, imm = inst
                self.regs[reg] = imm
                self.pc += 1
            elif op == "MOV_REG":
                _, dst, src = inst
                self.regs[dst] = self.regs[src]
                self.pc += 1
            elif op == "ADD_MEM":
                _, reg, base_reg, offset = inst
                addr = self.regs[base_reg] + offset
                self.regs[reg] += self.mem.read(addr)
                self.pc += 1
            elif op == "MUL_MEM":
                _, acc_reg, b1, o1, b2, o2 = inst
                v1 = self.mem.read(self.regs[b1] + o1)
                v2 = self.mem.read(self.regs[b2] + o2)
                self.regs[acc_reg] += v1 * v2
                self.pc += 1
            elif op == "MOV_MEM_R":
                _, addr, reg = inst
                self.mem.write(addr, self.regs[reg])
                self.pc += 1
            elif op == "INC":
                _, reg = inst
                self.regs[reg] += 1
                self.pc += 1
            elif op == "DEC":
                _, reg = inst
                self.regs[reg] -= 1
                self.pc += 1
            elif op == "LOOP":
                _, target = inst
                self.regs["CX"] -= 1
                if self.regs["CX"] != 0:
                    self.pc = target
                else:
                    self.pc += 1
            elif op == "CMP_SWAP":
                _, base_reg = inst
                idx = self.regs[base_reg]
                a = self.mem.read(idx)
                b = self.mem.read(idx + 1)
                if a > b:
                    self.mem.write(idx, b)
                    self.mem.write(idx + 1, a)
                self.pc += 1
            elif op == "JNZ":
                _, reg, target = inst
                if self.regs[reg] != 0:
                    self.pc = target
                else:
                    self.pc += 1
            else:
                raise ValueError(f"Unknown CISC instruction: {op}")

            if len(self.trace) < 150:
                self.trace.append(f"Cyc {self.cycles:>3} | PC={curr_pc:<2} | {str(inst):<28} (+{cost} cyc, {byte_len}B)")

        code_size_bytes = sum(self.ISA_SPECS[inst[0]][1] for inst in program)
        return {
            "arch": "CISC (Microcoded)",
            "ic": self.ic,
            "cycles": self.cycles,
            "cpi": round(self.cycles / self.ic, 2),
            "code_bytes": code_size_bytes,
            "stalls": 0,
            "mem_reads": self.mem.reads,
            "mem_writes": self.mem.writes,
            "trace": self.trace,
        }
