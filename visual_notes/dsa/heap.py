r"""Topic 3: Heap and priority queue.

A min-heap is a tree where every parent is <= its children, so the smallest
item is always at the top (the root). It is also a *complete* tree: every
level is full except maybe the last, which fills from left to right.

Because it is complete, we can store it in a plain array with no arrows at all:

          1                    index:  0  1  2  3  4  5
        /   \                  value: [1, 3, 2, 7, 4, 5]
       3     2
      / \   /          For the item at index i:
     7   4 5             left child  = 2*i + 1
                         right child = 2*i + 2
                         parent      = (i - 1) // 2

Two repair moves keep the heap rule true:
  - sift up:   a new item starts at the bottom and swaps with its parent while
               it is smaller than the parent.
  - sift down: after removing the top, the last item moves to the top and swaps
               with its smaller child while it is bigger than that child.
Each move walks one path from top to bottom, and a complete tree with n items is
only about log2(n) levels tall, so both are O(log n).

The array is a Python list used only as raw storage: we only ever append to the
end, remove from the end, and read/write by index. All heap logic is ours (no
heapq).
"""


class MinHeap:
    """Smallest item comes out first."""

    def __init__(self):
        self._data = []

    # Subclasses change this one method to flip the ordering (see MaxHeap).
    def _comes_first(self, a, b):
        """True if `a` should be closer to the top than `b`."""
        return a < b

    @classmethod
    def from_list(cls, items):
        """Build a heap from many items at once in O(n) ("heapify").

        Leaves are already valid little heaps, so we only sift down the
        non-leaf nodes, starting from the last one and moving backwards.
        This is faster than pushing items one by one (O(n log n)).
        """
        heap = cls()
        heap._data = list(items)  # copy so we don't change the caller's list
        for i in range(len(heap._data) // 2 - 1, -1, -1):
            heap._sift_down(i)
        return heap

    # ---------- main operations ----------

    def push(self, item):
        """Add an item. O(log n)."""
        self._data.append(item)  # put it at the bottom...
        self._sift_up(len(self._data) - 1)  # ...and let it bubble up

    def pop(self):
        """Remove and return the top item. O(log n)."""
        if not self._data:
            raise IndexError("pop from empty heap")
        top = self._data[0]
        last = self._data.pop()  # remove the bottom-right item
        if self._data:  # if anything is left, move it to the top and sink it
            self._data[0] = last
            self._sift_down(0)
        return top

    def peek(self):
        """Look at the top item without removing it. O(1)."""
        if not self._data:
            raise IndexError("peek from empty heap")
        return self._data[0]

    def __len__(self):
        return len(self._data)

    def is_empty(self):
        return len(self._data) == 0

    def __repr__(self):
        return f"{type(self).__name__}({self._data})"

    # ---------- the two repair moves ----------

    def _swap(self, i, j):
        self._data[i], self._data[j] = self._data[j], self._data[i]

    def _sift_up(self, i):
        while i > 0:
            parent = (i - 1) // 2
            if self._comes_first(self._data[i], self._data[parent]):
                self._swap(i, parent)
                i = parent
            else:
                break  # parent is already in the right order: done

    def _sift_down(self, i):
        n = len(self._data)
        while True:
            left, right = 2 * i + 1, 2 * i + 2
            best = i
            if left < n and self._comes_first(self._data[left], self._data[best]):
                best = left
            if right < n and self._comes_first(self._data[right], self._data[best]):
                best = right
            if best == i:
                break  # both children are fine: done
            self._swap(i, best)
            i = best


class MaxHeap(MinHeap):
    """Biggest item comes out first. Same code, opposite comparison."""

    def _comes_first(self, a, b):
        return a > b


class PriorityQueue:
    """Items come out in order of priority (smallest priority number first).

    Inside, we store (priority, order_added, item) in a MinHeap. Python compares
    tuples left to right, so the heap orders by priority first. `order_added`
    breaks ties so equal priorities come out first-come-first-served, and it
    also means we never have to compare the items themselves.
    """

    def __init__(self):
        self._heap = MinHeap()
        self._counter = 0

    def push(self, item, priority):
        self._heap.push((priority, self._counter, item))
        self._counter += 1

    def pop(self):
        """Remove and return the item with the smallest priority."""
        return self.pop_with_priority()[1]

    def pop_with_priority(self):
        """Remove the next item and return (priority, item)."""
        if self._heap.is_empty():
            raise IndexError("pop from empty priority queue")
        priority, _, item = self._heap.pop()
        return priority, item

    def peek(self):
        if self._heap.is_empty():
            raise IndexError("peek from empty priority queue")
        return self._heap.peek()[2]

    def __len__(self):
        return len(self._heap)

    def is_empty(self):
        return self._heap.is_empty()


def heap_sort(items):
    """Sort using a heap: heapify in O(n), then pop n times at O(log n) each.

    Total O(n log n). Returns a new sorted list.
    """
    heap = MinHeap.from_list(items)
    return [heap.pop() for _ in range(len(heap))]
