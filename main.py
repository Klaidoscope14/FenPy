import asyncio
from rolling_fenwick import AsyncFenwickTreeRollingWindow

async def main():
    print("Enhanced AsyncFenwickTreeRollingWindow demo")

    try:
        size = int(input("Enter window size (default 5): ") or "5")
    except Exception:
        size = 5

    backend = input("Backend (auto/python/cpp) [auto]: ").strip() or "auto"

    fen = AsyncFenwickTreeRollingWindow(size=size, backend=backend)

    raw = input("Enter comma separated values (or leave blank for sample): ").strip()
    if raw:
        values = [float(x) for x in raw.split(",") if x.strip()!='']
    else:
        values = [10,20,30,40,50,60,70,80]

    for v in values:
        await fen.update(v)
        s = await fen.sum()
        ma = s / fen.count if fen.count>0 else 0.0
        
        print(f"Added {v} | Sum={s:.3f} | MA={ma:.3f} | backend_used={'cpp' if fen._cpp_fenwick else 'python'}")

    print("Final snapshot:", fen.snapshot())

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Interrupted")