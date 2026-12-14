# DSA from scratch in Python

Six classic data structures written by hand, with no `dict`, `set`, `heapq` or
`collections` used for the structures themselves. Each file starts with a
plain-language explanation and drawing, and every method notes its time
complexity.

| # | File | What's inside | Tests |
|---|------|---------------|-------|
| 1 | `dsa/linked_list_stack_queue.py` | `LinkedList`, `Stack`, `Queue` | `tests/test_linked_list_stack_queue.py` |
| 2 | `dsa/hash_map.py` | `HashMap` (separate chaining + resizing) | `tests/test_hash_map.py` |
| 3 | `dsa/heap.py` | `MinHeap`, `MaxHeap`, `PriorityQueue`, `heap_sort` | `tests/test_heap.py` |
| 4 | `dsa/bst.py` | `BinarySearchTree` (insert/delete/traversals) | `tests/test_bst.py` |
| 5 | `dsa/graph.py` | `Graph` with BFS, DFS, Dijkstra, cycle check | `tests/test_graph.py` |
| 6 | `dsa/trie.py` | `Trie` (search, prefix count, autocomplete, delete) | `tests/test_trie.py` |

`demo.ipynb` walks through all six, step by step, with printed pictures of
what's happening inside.

Later topics are built from earlier ones. The graph uses our own HashMap,
LinkedList, Queue, Stack and PriorityQueue. The trie uses our HashMap.

## Setup (Windows PowerShell, run inside this folder)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Run the tests

```powershell
.\.venv\Scripts\python.exe -m pytest -v
```

One topic only:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_graph.py -v
```

## Open the notebook

Install Jupyter into the same virtual environment, then open it:

```powershell
.\.venv\Scripts\python.exe -m pip install notebook
.\.venv\Scripts\python.exe -m jupyter notebook demo.ipynb
```

You can also open `demo.ipynb` in VS Code (Python + Jupyter extensions). Pick
the `.venv` interpreter as the kernel.
