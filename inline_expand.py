#!/usr/bin/env python3
"""Function Inliner - Inline small function calls at call sites."""
import sys, re

def parse_functions(text):
    fns = {}
    lines = text.split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"def\s+(\w+)\s*\(([^)]*)\):", lines[i])
        if m:
            name, params = m.group(1), [p.strip() for p in m.group(2).split(",") if p.strip()]
            body = []; i += 1
            while i < len(lines) and (lines[i].startswith("    ") or not lines[i].strip()):
                body.append(lines[i][4:]); i += 1
            fns[name] = {"params": params, "body": body}
        else:
            i += 1
    return fns

def should_inline(fn, max_lines=5):
    return len([l for l in fn["body"] if l.strip()]) <= max_lines

def inline_call(text, fns):
    count = 0
    for name, fn in fns.items():
        if not should_inline(fn): continue
        pattern = rf"{name}\s*\(([^)]*)\)"
        for m in re.finditer(pattern, text):
            args = [a.strip() for a in m.group(1).split(",")]
            if len(args) == len(fn["params"]):
                body = "\n".join(fn["body"])
                for param, arg in zip(fn["params"], args):
                    body = re.sub(rf"\b{param}\b", arg, body)
                body = re.sub(r"return\s+", "", body).strip()
                text = text[:m.start()] + f"({body})" + text[m.end():]
                count += 1; break
    return text, count

def main():
    if len(sys.argv) < 2:
        print("Usage: inline_expand.py <file>"); sys.exit(1)
    with open(sys.argv[1]) as f:
        text = f.read()
    fns = parse_functions(text)
    inlinable = {n: f for n, f in fns.items() if should_inline(f)}
    print(f"Functions: {len(fns)}, Inlinable (≤5 lines): {len(inlinable)}")
    for name in inlinable:
        print(f"  ✓ {name}()")
    result, count = inline_call(text, fns)
    print(f"\nInlined {count} call site(s)")
    if count: print(f"\n=== Result ===\n{result}")

if __name__ == "__main__":
    main()
