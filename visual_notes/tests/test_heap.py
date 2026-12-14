import random

import pytest

from dsa.heap import MaxHeap, MinHeap, PriorityQueue, heap_sort


def is_valid_min_heap(data):
    """Every parent must be <= both of its children."""
    for i in range(len(data)):
        for child in (2 * i + 1, 2 * i + 2):
            if child < len(data) and data[i] > data[child]:
                return False
    return True


def test_min_heap_pops_in_ascending_order():
    h = MinHeap()
    for x in [5, 3, 8, 1, 9, 2]:
        h.push(x)
        assert is_valid_min_heap(h._data)
    assert h.peek() == 1
    assert [h.pop() for _ in range(6)] == [1, 2, 3, 5, 8, 9]
    assert h.is_empty()


def test_max_heap_pops_in_descending_order():
    h = MaxHeap()
    for x in [5, 3, 8, 1, 9, 2]:
        h.push(x)
    assert h.peek() == 9
    assert [h.pop() for _ in range(6)] == [9, 8, 5, 3, 2, 1]


def test_duplicates():
    h = MinHeap()
    for x in [2, 2, 1, 1, 3]:
        h.push(x)
    assert [h.pop() for _ in range(5)] == [1, 1, 2, 2, 3]


def test_empty_heap_errors():
    with pytest.raises(IndexError):
        MinHeap().pop()
    with pytest.raises(IndexError):
        MinHeap().peek()


def test_from_list_builds_valid_heap_without_changing_input():
    original = [9, 4, 7, 1, 8, 2, 6]
    h = MinHeap.from_list(original)
    assert is_valid_min_heap(h._data)
    assert original == [9, 4, 7, 1, 8, 2, 6]
    assert len(h) == 7


def test_heap_sort_random():
    random.seed(3)
    for size in [0, 1, 2, 10, 200]:
        nums = [random.randint(-50, 50) for _ in range(size)]
        assert heap_sort(nums) == sorted(nums)


def test_random_push_pop_matches_sorted():
    random.seed(4)
    h, expected = MinHeap(), []
    for _ in range(1000):
        if expected and random.random() < 0.4:
            expected.sort()
            assert h.pop() == expected.pop(0)
        else:
            x = random.randint(0, 1000)
            h.push(x)
            expected.append(x)
        assert is_valid_min_heap(h._data)


def test_priority_queue_order_and_ties():
    pq = PriorityQueue()
    pq.push("write tests", 2)
    pq.push("fix bug", 1)
    pq.push("lunch", 3)
    pq.push("review PR", 1)  # same priority as "fix bug", added later
    assert pq.peek() == "fix bug"
    assert len(pq) == 4
    assert [pq.pop() for _ in range(4)] == ["fix bug", "review PR", "write tests", "lunch"]
    assert pq.is_empty()


def test_priority_queue_items_need_not_be_comparable():
    pq = PriorityQueue()
    pq.push({"name": "b"}, 1)  # dicts can't be compared with <
    pq.push({"name": "a"}, 1)
    assert pq.pop_with_priority() == (1, {"name": "b"})


def test_priority_queue_empty_errors():
    with pytest.raises(IndexError):
        PriorityQueue().pop()
    with pytest.raises(IndexError):
        PriorityQueue().peek()


def test_kth_largest_with_min_heap():
    """LeetCode 215 style: keep a min-heap of size k; its top is the kth largest."""

    def kth_largest(nums, k):
        h = MinHeap()
        for n in nums:
            h.push(n)
            if len(h) > k:
                h.pop()  # throw away the smallest, keep the k biggest
        return h.peek()

    assert kth_largest([3, 2, 1, 5, 6, 4], 2) == 5
    assert kth_largest([3, 2, 3, 1, 2, 4, 5, 5, 6], 4) == 4
