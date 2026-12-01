class RISCCPU:
    """
    Classical Load/Store RISC Core (MIPS / RISC-V style):
    - 16 General Purpose Registers (R0 is hardwired to 0)
    - Fixed 4-byte (32-bit) instructions
    - 5-stage pipeline (IF, ID, EX, MEM, WB)
    - Models Load-Use data hazards (+1 stall) and Taken Branch penalties (+2 flush cycles)
    """

    def __init__(self, memory):
        self.mem = memory
        self.regs = [0] * 16
        self.pc = 0
        self.ic = 0
        self.cycles = 0
        self.stalls = 0
        self.last_load_reg = None
        self.trace = []

    def run(self, program):
        if not program:
            return {}

        self.cycles = 4  # Pipeline fill overhead
        self.trace = ["[INIT] 5-Stage Pipeline Fill (+4 cycles)"]

        while self.pc < len(program):
            inst = program[self.pc]
            op = inst[0]
            curr_pc = self.pc
            self.ic += 1
            self.cycles += 1
            note = ""

            # 1. Load-Use Data Hazard detection
            src_regs = self._get_source_regs(inst)
            if self.last_load_reg is not None and self.last_load_reg in src_regs:
                self.cycles += 1
                self.stalls += 1
                note += " | STALL: Load-Use Hazard (+1 cyc)"
            self.last_load_reg = None

            # 2. Instruction Execution
            if op == "MOVI":
                _, rd, imm = inst
                self.regs[rd] = imm
                self.pc += 1
            elif op == "LOAD":
                _, rd, rs, offset = inst
                addr = self.regs[rs] + offset
                self.regs[rd] = self.mem.read(addr)
                self.last_load_reg = rd
                self.pc += 1
            elif op == "STORE":
                _, rs, rbase, offset = inst
                addr = self.regs[rbase] + offset
                self.mem.write(addr, self.regs[rs])
                self.pc += 1
            elif op == "ADD":
                _, rd, rs1, rs2 = inst
                self.regs[rd] = self.regs[rs1] + self.regs[rs2]
                self.pc += 1
            elif op == "SUB":
                _, rd, rs1, rs2 = inst
                self.regs[rd] = self.regs[rs1] - self.regs[rs2]
                self.pc += 1
            elif op == "MUL":
                _, rd, rs1, rs2 = inst
                self.regs[rd] = self.regs[rs1] * self.regs[rs2]
                self.pc += 1
            elif op == "ADDI":
                _, rd, rs1, imm = inst
                self.regs[rd] = self.regs[rs1] + imm
                self.pc += 1
            elif op == "BNE":
                _, rs1, rs2, target = inst
                if self.regs[rs1] != self.regs[rs2]:
                    self.pc = target
                    self.cycles += 2
                    self.stalls += 2
                    note += " | FLUSH: Branch Taken (+2 cyc)"
                else:
                    self.pc += 1
            elif op == "BLE":
                _, rs1, rs2, target = inst
                if self.regs[rs1] <= self.regs[rs2]:
                    self.pc = target
                    self.cycles += 2
                    self.stalls += 2
                    note += " | FLUSH: Branch Taken (+2 cyc)"
                else:
                    self.pc += 1
            elif op == "BGT":
                _, rs1, rs2, target = inst
                if self.regs[rs1] > self.regs[rs2]:
                    self.pc = target
                    self.cycles += 2
                    self.stalls += 2
                    note += " | FLUSH: Branch Taken (+2 cyc)"
                else:
                    self.pc += 1
            else:
                raise ValueError(f"Unknown RISC instruction: {op}")

            self.regs[0] = 0
            if len(self.trace) < 150:
                self.trace.append(f"Cyc {self.cycles:>3} | PC={curr_pc:<2} | {str(inst):<26}{note}")

        code_size_bytes = len(program) * 4
        return {
            "arch": "RISC (Pipelined)",
            "ic": self.ic,
            "cycles": self.cycles,
            "cpi": round(self.cycles / self.ic, 2),
            "code_bytes": code_size_bytes,
            "stalls": self.stalls,
            "mem_reads": self.mem.reads,
            "mem_writes": self.mem.writes,
            "trace": self.trace,
        }

    def _get_source_regs(self, inst):
        op = inst[0]
        if op == "LOAD":
            return [inst[2]]
        elif op == "STORE":
            return [inst[1], inst[2]]
        elif op in ("ADD", "SUB", "MUL"):
            return [inst[2], inst[3]]
        elif op == "ADDI":
            return [inst[2]]
        elif op in ("BNE", "BLE", "BGT"):
            return [inst[1], inst[2]]
        return []
