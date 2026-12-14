r"""Topic 6: Trie (prefix tree).

A trie stores words one letter per level. Words that start the same way share
the same path from the top, so every prefix is stored only once.

Words: "car", "cat", "cart", "dog"

            (root)
            /    \
           c      d
           |      |
           a      o
          / \     |
         r*  t*   g*        * = "a word ends here"
         |
         t*

"ca" is a prefix of three words, but its two nodes exist only once.

To look up a word we just follow its letters from the root, one node per
letter. So the cost depends on the LENGTH of the word (call it L), not on how
many words are stored. That is why tries are great for autocomplete and
spell-check.

Each node keeps:
  - children: our HashMap from a letter to the next node
  - is_end: True if a word finishes exactly here
  - pass_count: how many stored words pass through this node; this lets us
    answer "how many words start with X?" instantly and makes delete easy.
"""

from dsa.hash_map import HashMap
from dsa.linked_list_stack_queue import Stack


class TrieNode:
    def __init__(self):
        self.children = HashMap()  # letter -> TrieNode
        self.is_end = False
        self.pass_count = 0  # number of stored words that go through this node


class Trie:
    def __init__(self, words=None):
        self.root = TrieNode()
        if words is not None:
            for word in words:
                self.insert(word)

    def __len__(self):
        """Number of distinct words stored (every word passes through the root)."""
        return self.root.pass_count

    # ---------- helpers ----------

    def _walk(self, text):
        """Follow `text` letter by letter. Return the last node, or None if the path breaks."""
        node = self.root
        for letter in text:
            node = node.children.get(letter)
            if node is None:
                return None
        return node

    # ---------- main operations ----------

    def insert(self, word):
        """Add a word. O(L). Returns False if it was already there."""
        if self.search(word):
            return False  # don't double-count pass_count
        node = self.root
        node.pass_count += 1
        for letter in word:
            child = node.children.get(letter)
            if child is None:  # no path yet: build it
                child = TrieNode()
                node.children[letter] = child
            child.pass_count += 1
            node = child
        node.is_end = True
        return True

    def search(self, word):
        """Is this exact word stored? O(L)."""
        node = self._walk(word)
        return node is not None and node.is_end

    def __contains__(self, word):
        return self.search(word)

    def starts_with(self, prefix):
        """Does any stored word begin with `prefix`? O(L)."""
        return self.count_prefix(prefix) > 0

    def count_prefix(self, prefix):
        """How many stored words begin with `prefix`? O(L) thanks to pass_count."""
        node = self._walk(prefix)
        return 0 if node is None else node.pass_count

    def delete(self, word):
        """Remove a word. O(L). Returns False if it wasn't stored.

        Walk down the word, lowering pass_count on each node. If a node's count
        hits 0, no other word uses it (or anything under it), so we cut that
        branch off and stop.
        """
        if not self.search(word):
            return False
        node = self.root
        node.pass_count -= 1
        for letter in word:
            child = node.children[letter]
            child.pass_count -= 1
            if child.pass_count == 0:
                node.children.remove(letter)  # prune the whole unused branch
                return True
            node = child
        node.is_end = False  # the path is still used by longer words
        return True

    def words_with_prefix(self, prefix=""):
        """All stored words that start with `prefix` (autocomplete), sorted.

        O(L + size of the branch under the prefix) to collect, plus sorting.
        We explore the branch with our own Stack, carrying the text built so far.
        """
        start = self._walk(prefix)
        if start is None:
            return []
        found = []
        stack = Stack()
        stack.push((start, prefix))
        while not stack.is_empty():
            node, text = stack.pop()
            if node.is_end:
                found.append(text)
            for letter, child in node.children.items():
                stack.push((child, text + letter))
        found.sort()  # HashMap has no fixed order, so sort for a stable result
        return found

    def longest_common_prefix(self):
        """Longest prefix shared by ALL stored words. O(length of that prefix).

        Walk down from the root while there is exactly one way to go and no
        word has ended yet.
        """
        if len(self) == 0:
            return ""
        prefix = ""
        node = self.root
        while len(node.children) == 1 and not node.is_end:
            letter, child = next(node.children.items())
            prefix += letter
            node = child
        return prefix

    def __repr__(self):
        return f"Trie({self.words_with_prefix()})"
