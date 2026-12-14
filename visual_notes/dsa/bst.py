r"""Topic 4: Binary search tree (BST).

A binary tree is made of nodes, and each node has up to two children: left and
right. A *search* tree adds one rule, and it holds at every node:

    everything in the LEFT subtree  < the node's key
    everything in the RIGHT subtree > the node's key

            8
          /   \
         3     10
        / \      \
       1   6      14
          / \    /
         4   7  13

To find a key, start at the root and go left if the key is smaller, right if
it is bigger. Each step throws away a whole side of the tree, like binary
search on a sorted array. So the work depends on the tree's *height*:
  - balanced tree (like above): height is about log2(n), so O(log n)
  - unlucky tree (insert 1, 2, 3, 4... in order): it becomes a straight line,
    height n, so O(n). Self-balancing trees (AVL, red-black) fix this; this
    is a plain BST to learn the basics.

Visiting the tree "in order" (left, node, right) gives the keys sorted.

All loops here are iterative (no recursion), so a tall, unbalanced tree can't
hit Python's recursion limit. Traversals use our own Stack and Queue.
"""

from dsa.linked_list_stack_queue import Queue, Stack


class BSTNode:
    def __init__(self, key):
        self.key = key
        self.left = None
        self.right = None

    def __repr__(self):
        return f"BSTNode({self.key!r})"


class BinarySearchTree:
    """A set of keys kept in sorted order. Duplicate keys are ignored."""

    def __init__(self, keys=None):
        self.root = None
        self._size = 0
        if keys is not None:
            for key in keys:
                self.insert(key)

    def __len__(self):
        return self._size

    def is_empty(self):
        return self._size == 0

    # ---------- insert / search ----------

    def insert(self, key):
        """Add `key`. Returns True if added, False if it was already there. O(h)."""
        new_node = BSTNode(key)
        if self.root is None:
            self.root = new_node
            self._size += 1
            return True
        current = self.root
        while True:
            if key == current.key:
                return False  # no duplicates
            if key < current.key:
                if current.left is None:  # found an empty spot on the left
                    current.left = new_node
                    break
                current = current.left
            else:
                if current.right is None:  # found an empty spot on the right
                    current.right = new_node
                    break
                current = current.right
        self._size += 1
        return True

    def contains(self, key):
        """True if `key` is in the tree. O(h), where h is the height."""
        current = self.root
        while current is not None:
            if key == current.key:
                return True
            current = current.left if key < current.key else current.right
        return False

    def __contains__(self, key):
        return self.contains(key)

    def find_min(self):
        """Smallest key: keep going left. O(h)."""
        if self.root is None:
            raise ValueError("find_min on empty tree")
        current = self.root
        while current.left is not None:
            current = current.left
        return current.key

    def find_max(self):
        """Biggest key: keep going right. O(h)."""
        if self.root is None:
            raise ValueError("find_max on empty tree")
        current = self.root
        while current.right is not None:
            current = current.right
        return current.key

    # ---------- delete ----------

    def delete(self, key):
        """Remove `key`. Returns True if removed, False if it wasn't there. O(h).

        Three cases for the node we want to remove:
          1. no children  -> just cut it off.
          2. one child    -> let the child take its place.
          3. two children -> copy in its "successor" (the smallest key in its
             right subtree, i.e. the next bigger key), then delete that
             successor node instead. The successor never has a left child,
             so deleting it is always case 1 or 2.
        """
        # Step 1: find the node and remember its parent.
        parent, node = None, self.root
        while node is not None and node.key != key:
            parent = node
            node = node.left if key < node.key else node.right
        if node is None:
            return False

        # Step 2 (case 3): two children -> swap in the successor's key.
        if node.left is not None and node.right is not None:
            successor_parent, successor = node, node.right
            while successor.left is not None:
                successor_parent, successor = successor, successor.left
            node.key = successor.key
            # From here on, the node to physically remove is the successor.
            parent, node = successor_parent, successor

        # Step 3 (cases 1 and 2): node has at most one child; link past it.
        child = node.left if node.left is not None else node.right
        if parent is None:
            self.root = child
        elif parent.left is node:
            parent.left = child
        else:
            parent.right = child
        self._size -= 1
        return True

    # ---------- traversals (ways to visit every node) ----------

    def inorder(self):
        """Left, node, right. Gives keys in sorted order. O(n)."""
        result = []
        stack = Stack()
        current = self.root
        while current is not None or not stack.is_empty():
            while current is not None:  # go as far left as we can
                stack.push(current)
                current = current.left
            current = stack.pop()  # visit the leftmost unvisited node
            result.append(current.key)
            current = current.right  # then do the same for its right side
        return result

    def preorder(self):
        """Node, left, right. Useful for copying a tree. O(n)."""
        result = []
        if self.root is None:
            return result
        stack = Stack()
        stack.push(self.root)
        while not stack.is_empty():
            node = stack.pop()
            result.append(node.key)
            # push right first so left is popped (visited) first
            if node.right is not None:
                stack.push(node.right)
            if node.left is not None:
                stack.push(node.left)
        return result

    def postorder(self):
        """Left, right, node. Useful for deleting a tree bottom-up. O(n).

        Trick: do "node, right, left" with one stack, pushing results onto a
        second stack; popping the second stack reverses it to left, right, node.
        """
        result = []
        if self.root is None:
            return result
        work, output = Stack(), Stack()
        work.push(self.root)
        while not work.is_empty():
            node = work.pop()
            output.push(node.key)
            if node.left is not None:
                work.push(node.left)
            if node.right is not None:
                work.push(node.right)
        while not output.is_empty():
            result.append(output.pop())
        return result

    def level_order(self):
        """Level by level, top to bottom, left to right (BFS). O(n).

        Returns a list of levels, e.g. [[8], [3, 10], [1, 6, 14], [4, 7, 13]].
        """
        levels = []
        if self.root is None:
            return levels
        queue = Queue()
        queue.enqueue(self.root)
        while not queue.is_empty():
            level = []
            for _ in range(len(queue)):  # everything in the queue right now is one level
                node = queue.dequeue()
                level.append(node.key)
                if node.left is not None:
                    queue.enqueue(node.left)
                if node.right is not None:
                    queue.enqueue(node.right)
            levels.append(level)
        return levels

    def height(self):
        """Number of levels. Empty tree = 0, a single node = 1. O(n)."""
        return len(self.level_order())

    def __iter__(self):
        return iter(self.inorder())

    def kth_smallest(self, k):
        """k-th smallest key (k starts at 1). Stops early: O(h + k)."""
        if k < 1 or k > self._size:
            raise IndexError("k out of range")
        stack = Stack()
        current = self.root
        while True:
            while current is not None:
                stack.push(current)
                current = current.left
            current = stack.pop()
            k -= 1
            if k == 0:
                return current.key
            current = current.right

    def is_valid(self):
        """Check the BST rule holds everywhere (used by tests). O(n)."""
        keys = self.inorder()
        return all(keys[i] < keys[i + 1] for i in range(len(keys) - 1))

    def __repr__(self):
        return f"BinarySearchTree({self.inorder()})"
