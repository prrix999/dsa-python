import random

import pytest

from dsa.linked_list_stack_queue import LinkedList, Queue, Stack


# ---------------- LinkedList ----------------

def test_new_list_is_empty():
    ll = LinkedList()
    assert len(ll) == 0
    assert ll.is_empty()
    assert ll.head is None and ll.tail is None
    assert ll.to_list() == []


def test_append_and_prepend():
    ll = LinkedList()
    ll.append(2)
    ll.append(3)
    ll.prepend(1)
    assert ll.to_list() == [1, 2, 3]
    assert ll.head.value == 1
    assert ll.tail.value == 3
    assert len(ll) == 3


def test_build_from_values():
    assert LinkedList([5, 6, 7]).to_list() == [5, 6, 7]


def test_insert_at_front_middle_end():
    ll = LinkedList([1, 3])
    ll.insert(1, 2)
    ll.insert(0, 0)
    ll.insert(4, 4)
    assert ll.to_list() == [0, 1, 2, 3, 4]
    assert ll.tail.value == 4


def test_insert_bad_index():
    ll = LinkedList([1])
    with pytest.raises(IndexError):
        ll.insert(5, 9)
    with pytest.raises(IndexError):
        ll.insert(-1, 9)


def test_pop_front_and_back():
    ll = LinkedList([1, 2, 3])
    assert ll.pop_front() == 1
    assert ll.pop_back() == 3
    assert ll.to_list() == [2]
    assert ll.pop_back() == 2
    assert ll.is_empty()
    assert ll.head is None and ll.tail is None


def test_pop_from_empty_raises():
    with pytest.raises(IndexError):
        LinkedList().pop_front()
    with pytest.raises(IndexError):
        LinkedList().pop_back()


def test_remove_head_middle_tail():
    ll = LinkedList([1, 2, 3, 4])
    ll.remove(1)
    ll.remove(3)
    ll.remove(4)
    assert ll.to_list() == [2]
    assert ll.head is ll.tail
    ll.append(5)  # tail must still be correct after removing the old tail
    assert ll.to_list() == [2, 5]


def test_remove_missing_raises():
    with pytest.raises(ValueError):
        LinkedList([1, 2]).remove(99)


def test_get_find_contains():
    ll = LinkedList(["a", "b", "c"])
    assert ll.get(0) == "a"
    assert ll.get(2) == "c"
    assert ll.find("b") == 1
    assert ll.find("z") == -1
    assert "c" in ll and "z" not in ll
    with pytest.raises(IndexError):
        ll.get(3)


def test_reverse():
    ll = LinkedList([1, 2, 3, 4])
    ll.reverse()
    assert ll.to_list() == [4, 3, 2, 1]
    assert ll.head.value == 4 and ll.tail.value == 1
    ll.append(0)  # tail pointer must be right after reversing
    assert ll.to_list() == [4, 3, 2, 1, 0]


def test_reverse_empty_and_single():
    empty = LinkedList()
    empty.reverse()
    assert empty.to_list() == []
    one = LinkedList([7])
    one.reverse()
    assert one.to_list() == [7]


def test_matches_python_list_on_random_operations():
    random.seed(1)
    ll, expected = LinkedList(), []
    for _ in range(500):
        op = random.choice(["append", "prepend", "pop_front", "pop_back", "insert"])
        if op == "append":
            v = random.randint(0, 99)
            ll.append(v)
            expected.append(v)
        elif op == "prepend":
            v = random.randint(0, 99)
            ll.prepend(v)
            expected.insert(0, v)
        elif op == "insert":
            i = random.randint(0, len(expected))
            v = random.randint(0, 99)
            ll.insert(i, v)
            expected.insert(i, v)
        elif expected:
            if op == "pop_front":
                assert ll.pop_front() == expected.pop(0)
            else:
                assert ll.pop_back() == expected.pop()
        assert ll.to_list() == expected
        assert len(ll) == len(expected)


# ---------------- Stack ----------------

def test_stack_is_lifo():
    s = Stack()
    for x in [1, 2, 3]:
        s.push(x)
    assert len(s) == 3
    assert s.peek() == 3
    assert [s.pop(), s.pop(), s.pop()] == [3, 2, 1]
    assert s.is_empty()


def test_stack_empty_errors():
    s = Stack()
    with pytest.raises(IndexError):
        s.pop()
    with pytest.raises(IndexError):
        s.peek()


def test_stack_valid_parentheses():
    """LeetCode 20 style: a stack checks if brackets are balanced."""

    def is_valid(text):
        pairs = {")": "(", "]": "[", "}": "{"}
        stack = Stack()
        for ch in text:
            if ch in "([{":
                stack.push(ch)
            elif stack.is_empty() or stack.pop() != pairs[ch]:
                return False
        return stack.is_empty()

    assert is_valid("()[]{}")
    assert is_valid("{[()]}")
    assert not is_valid("(]")
    assert not is_valid("((")


# ---------------- Queue ----------------

def test_queue_is_fifo():
    q = Queue()
    for x in [1, 2, 3]:
        q.enqueue(x)
    assert q.peek() == 1
    assert [q.dequeue(), q.dequeue()] == [1, 2]
    q.enqueue(4)
    assert [q.dequeue(), q.dequeue()] == [3, 4]
    assert q.is_empty()


def test_queue_empty_errors():
    q = Queue()
    with pytest.raises(IndexError):
        q.dequeue()
    with pytest.raises(IndexError):
        q.peek()


def test_queue_reuse_after_emptying():
    q = Queue()
    q.enqueue("a")
    q.dequeue()
    q.enqueue("b")  # tail must have been reset when the queue emptied
    assert q.dequeue() == "b"
