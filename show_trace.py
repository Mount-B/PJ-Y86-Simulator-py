#!/usr/bin/env python3
"""演示助手：把 cpu.py 输出的 JSON 轨迹浓缩成 PC 序列和跳转表。

用法：
    python3 show_trace.py test/asumr.yo

它只是把 cpu.py 的结果换一种可读的形式打印出来，不参与自动评分。
"""
import json
import re
import subprocess
import sys


def load_insns(path):
    """从 .yo 里解析每条指令：起始地址 -> (顺序下一条地址, 汇编写法)"""
    nxt = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            m = re.match(r"\s*0x([0-9a-fA-F]+):\s*([0-9a-fA-F]+)\s*\|(.*)", line)
            if not m:
                continue
            addr = int(m.group(1), 16)
            nbytes = len(m.group(2)) // 2
            nxt[addr] = (addr + nbytes, m.group(3).strip())
    return nxt


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "test/asumr.yo"
    out = subprocess.run(
        [sys.executable, "cpu.py"],
        stdin=open(path, encoding="utf-8"),
        capture_output=True,
        text=True,
    )
    if out.returncode != 0:
        print(out.stderr)
        sys.exit(1)

    trace = json.loads(out.stdout)
    insns = load_insns(path)
    pcs = [0] + [s["PC"] for s in trace]

    print(f"cycles : {len(trace)}")
    print("PC     : " + " -> ".join(f"0x{p:x}" for p in pcs))
    print("jumps  :")
    seen_halt = False
    for i in range(1, len(pcs)):
        prev, cur = pcs[i - 1], pcs[i]
        if prev not in insns:
            continue
        expected, text = insns[prev]
        if expected == prev:      # 比如 .pos 之类的行
            continue
        if cur != expected:
            print(f"  step {i:2d}: 0x{prev:04x} -> 0x{cur:04x}   [{text[:48]}]")
        if cur == prev and "halt" in text:
            seen_halt = True

    last = trace[-1]
    print(f"final  : PC=0x{last['PC']:x} STAT={last['STAT']}")
    interesting = {k: v for k, v in last["REG"].items() if v != 0}
    print("REG≠0  : " + ", ".join(f"{k}=0x{v & 0xffffffffffffffff:x}" for k, v in interesting.items()))


if __name__ == "__main__":
    main()
