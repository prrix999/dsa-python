"""Topic 1: Linked list, stack and queue.

A linked list is a chain of small boxes called nodes. Each node holds one value
and an arrow (a reference) to the next node. We only remember where the chain
starts (the head) and where it ends (the tail).

    head                                   tail
     |                                      |
    [10 | -]--> [20 | -]--> [30 | -]--> [40 | None]

Unlike a Python list, nodes are not stored side by side in memory, so we cannot
jump straight to "item number 3". We have to walk from the head. In exchange,
adding or removing at the front never has to shift anything.

A stack and a queue are built on top of this linked list further down.
"""


class Node:
    """One box in the chain: a value plus a link to the next box."""

    def __init__(self, value, next=None):
        self.value = value
        self.next = next  # the next Node, or None if this is the last one

    def __repr__(self):
        return f"Node({self.value!r})"


class LinkedList:
    """A singly linked list (each node only points forward)."""

    def __init__(self, values=None):
        self.head = None  # first node
        self.tail = None  # last node, kept so append is fast
        self._size = 0
        if values is not None:
            for value in values:
                self.append(value)

    # ---------- small helpers ----------

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    def __iter__(self):
        """Walk from head to tail, handing out each value."""
        current = self.head
        while current is not None:
            yield current.value
            current = current.next

    def __repr__(self):
        return "LinkedList([" + ", ".join(repr(v) for v in self) + "])"

    def to_list(self):
        """Copy the values into a normal Python list (handy for printing/tests)."""
        return [value for value in self]

    def _check_index(self, index, allow_end=False):
        upper = self._size if allow_end else self._size - 1
        if index < 0 or index > upper:
            raise IndexError("linked list index out of range")

    def _node_at(self, index):
        """Walk forward `index` steps from the head. O(n)."""
        current = self.head
        for _ in range(index):
            current = current.next
        return current

    # ---------- adding ----------

    def prepend(self, value):
        """Add to the front. O(1): just make a new head."""
        self.head = Node(value, self.head)
        if self.tail is None:  # list was empty, so the new node is also the tail
            self.tail = self.head
        self._size += 1

    def append(self, value):
        """Add to the back. O(1) because we remember the tail."""
        new_node = Node(value)
        if self.tail is None:
            self.head = self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._size += 1

    def insert(self, index, value):
        """Put `value` so that it ends up at position `index`. O(n)."""
        self._check_index(index, allow_end=True)
        if index == 0:
            self.prepend(value)
        elif index == self._size:
            self.append(value)
        else:
            before = self._node_at(index - 1)
            before.next = Node(value, before.next)  # splice the new node in
            self._size += 1

    # ---------- removing ----------

    def pop_front(self):
        """Remove and return the first value. O(1)."""
        if self.head is None:
            raise IndexError("pop from empty linked list")
        old_head = self.head
        self.head = old_head.next
        if self.head is None:  # list is now empty
            self.tail = None
        self._size -= 1
        return old_head.value

    def pop_back(self):
        """Remove and return the last value.

        O(n): with only forward arrows we must walk to the node *before* the
        tail so we can cut the tail off. (A doubly linked list fixes this.)
        """
        if self.head is None:
            raise IndexError("pop from empty linked list")
        if self.head is self.tail:  # only one node
            return self.pop_front()
        before_tail = self._node_at(self._size - 2)
        value = self.tail.value
        before_tail.next = None
        self.tail = before_tail
        self._size -= 1
        return value

    def remove(self, value):
        """Remove the first node holding `value`. O(n). Raises ValueError if absent."""
        previous = None
        current = self.head
        while current is not None:
            if current.value == value:
                if previous is None:  # removing the head
                    self.head = current.next
                else:  # skip over `current`
                    previous.next = current.next
                if current is self.tail:
                    self.tail = previous
                self._size -= 1
                return
            previous, current = current, current.next
        raise ValueError(f"{value!r} not in linked list")

    # ---------- looking things up ----------

    def get(self, index):
        """Return the value at `index`. O(n) because we have to walk there."""
        self._check_index(index)
        return self._node_at(index).value

    def find(self, value):
        """Return the position of `value`, or -1 if it is not there. O(n)."""
        for index, current_value in enumerate(self):
            if current_value == value:
                return index
        return -1

    def __contains__(self, value):
        return self.find(value) != -1

    # ---------- classic interview move ----------

    def reverse(self):
        """Flip the list in place. O(n) time, O(1) extra space.

        Walk the chain once and turn every arrow around:
            before: 1 -> 2 -> 3 -> None
            after:  None <- 1 <- 2 <- 3
        """
        previous = None
        current = self.head
        self.tail = self.head  # the old head becomes the new tail
        while current is not None:
            next_node = current.next  # remember where to go next
            current.next = previous  # turn the arrow around
            previous = current  # step forward
            current = next_node
        self.head = previous


class Stack:
    """Last In, First Out (LIFO), like a stack of plates.

    We push and pop at the *head* of a linked list, because both are O(1) there.
    """

    def __init__(self):
        self._items = LinkedList()

    def push(self, value):
        self._items.prepend(value)

    def pop(self):
        if self._items.is_empty():
            raise IndexError("pop from empty stack")
        return self._items.pop_front()

    def peek(self):
        """Look at the top item without removing it."""
        if self._items.is_empty():
            raise IndexError("peek from empty stack")
        return self._items.head.value

    def is_empty(self):
        return self._items.is_empty()

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Stack(top -> {self._items.to_list()})"


class Queue:
    """First In, First Out (FIFO), like a line at a ticket counter.

    New people join at the *tail* (append, O(1) thanks to the tail pointer) and
    leave from the *head* (pop_front, O(1)).
    """

    def __init__(self):
        self._items = LinkedList()

    def enqueue(self, value):
        self._items.append(value)

    def dequeue(self):
        if self._items.is_empty():
            raise IndexError("dequeue from empty queue")
        return self._items.pop_front()

    def peek(self):
        """Look at the front item without removing it."""
        if self._items.is_empty():
            raise IndexError("peek from empty queue")
        return self._items.head.value

    def is_empty(self):
        return self._items.is_empty()

    def __len__(self):
        return len(self._items)

    def __repr__(self):
        return f"Queue(front -> {self._items.to_list()})"
