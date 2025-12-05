## FenPy

A **rolling window implementation** backed by a **Fenwick Tree (Binary Indexed Tree)**.

This library supports:

* High-performance rolling window updates (O(log n))
* Async & sync APIs
* Optional C++ backend via pybind11
* Batch updates
* Rolling statistics (sum, MA, variance, EWMA, VWAP)
* Streaming adapters
* Full pytest suite

---

## File Structure

```
rolling_fenwick_repo/
├─ README.md
├─ .gitignore
├─ setup.py                # Build script for C++ extension (pybind11)
├─ rolling_fenwick.py      # Main Python module
├─ main.py                 # CLI demo
├─ cpp/
│  ├─ fenwick.cpp          # C++ Fenwick tree implementation
│  └─ binding.cpp          # pybind11 binding
└─ tests/
   └─ test_rolling.py
```

---

## Pure Python Mode

You **don’t need** the C++ backend in this mode.

### 1. Clone & Setup

```bash
cd rolling_fenwick_repo
python3 -m venv .venv
source .venv/bin/activate
pip install -U pip pytest
```

### 2. Run Demo

```bash
python main.py
```

Press enter for defaults or enter values manually.

### 3. Run Tests

```bash
pytest -q
```

---

## Build C++ Backend (pybind11)

## This method will use C++ backend , greatly increasing speed

Improves performance for large-scale or low-latency use.

### Requirements

* Python headers
* `pybind11` installed

### Build

```bash
pip install pybind11 setuptools wheel
python setup.py build_ext --inplace
```

After building, a file like `fenwick_cpp.cpython-313-darwin.so` appears.

`rolling_fenwick.py` automatically detects and uses it.

---

## API Overview

### Async API — `AsyncFenwickTreeRollingWindow`

```python
w = AsyncFenwickTreeRollingWindow(size=5, backend="auto")
await w.update(value)
await w.update_batch(list_of_values)
total = await w.sum()
ma = await w.moving_average()
var = await w.variance()
ew = await w.ewma(alpha=0.3)
v = await w.vwap(prices, volumes)
```

### Sync API — `FenwickRollingWindowSync`

```python
w = FenwickRollingWindowSync(5)
w.update(10)
w.update_batch([1,2,3,4])
s = w.sum()
```

### Debug Helper

```python
snapshot = w.snapshot()
```

---

## Rolling Statistics Implemented

* **Sum** — `sum()`
* **Moving Average (MA)** — `moving_average()`
* **Variance** — `variance()`
* **EWMA** — `ewma(alpha)`
* **VWAP** — `vwap(prices, volumes)`

---

## Testing

Run full suite:

```bash
pytest -q
```

If pytest cannot import the module:

```bash
PYTHONPATH=. pytest -q
```

A `tests/conftest.py` can also be added to automatically insert project root into `sys.path`.

---

## Troubleshooting

### `ModuleNotFoundError: rolling_fenwick`

Run pytest from project root:

```bash
cd Rolling_Fenwick
pytest -q
```

Or:

```bash
export PYTHONPATH=$(pwd)
```

---

### Pytest hangs

Occurs if old async batch logic blocks event loop.

---

## Future Improvements

* Rolling STDDEV
* Approximate quantiles (t-digest)
* Rust backend 
* Benchmark suite (micro + macro)