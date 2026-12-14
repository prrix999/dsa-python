"""Topic 2: Hash map (our own version of Python's dict).

Idea: keep a fixed row of slots called "buckets". To store a key we:
  1. turn the key into a big number with a hash function,
  2. take that number modulo the number of buckets to pick one bucket,
  3. put the (key, value) pair in that bucket.

Looking a key up repeats steps 1-2 and only checks that one bucket, so on
average it takes the same tiny amount of time no matter how many keys we have.

Two different keys can land in the same bucket (a "collision"). We handle that
with *separate chaining*: each bucket is the start of a small linked chain of
entries, and we walk the chain to find the right key.

    bucket 0: None
    bucket 1: ("cat", 3) -> ("dog", 5) -> None     <- collision, both hashed to 1
    bucket 2: ("owl", 1) -> None
    bucket 3: None

If the chains get long, everything slows down. So once the map is 75% full
(the "load factor") we double the number of buckets and re-place every entry.

Note: we use Python's built-in hash() only to turn a key into a number.
The buckets, chaining, and resizing are all ours. The bucket row itself is a
plain fixed-size Python list used as a raw array (we never call dict/set).
"""


class _Entry:
    """One key/value pair inside a bucket's chain."""

    def __init__(self, key, value, next=None):
        self.key = key
        self.value = value
        self.next = next


class HashMap:
    _INITIAL_CAPACITY = 8
    _MAX_LOAD_FACTOR = 0.75  # grow when size / buckets goes above this

    def __init__(self, capacity=_INITIAL_CAPACITY):
        if capacity < 1:
            raise ValueError("capacity must be at least 1")
        self._buckets = [None] * capacity  # each slot: first _Entry in chain, or None
        self._size = 0

    # ---------- the core trick ----------

    def _bucket_index(self, key, bucket_count=None):
        """Pick which bucket a key lives in."""
        if bucket_count is None:
            bucket_count = len(self._buckets)
        # % keeps the index between 0 and bucket_count - 1 (also for negative hashes)
        return hash(key) % bucket_count

    def _find_entry(self, key):
        """Walk the key's chain. Return its _Entry, or None if the key is missing."""
        entry = self._buckets[self._bucket_index(key)]
        while entry is not None:
            if entry.key == key:
                return entry
            entry = entry.next
        return None

    # ---------- main operations ----------

    def put(self, key, value):
        """Add a key or update its value. Average O(1)."""
        existing = self._find_entry(key)
        if existing is not None:
            existing.value = value  # key already there: just overwrite
            return
        index = self._bucket_index(key)
        # Add the new entry at the *front* of the chain: O(1), no walking needed.
        self._buckets[index] = _Entry(key, value, self._buckets[index])
        self._size += 1
        if self._size / len(self._buckets) > self._MAX_LOAD_FACTOR:
            self._resize(len(self._buckets) * 2)

    def get(self, key, default=None):
        """Return the value for `key`, or `default` if missing. Average O(1)."""
        entry = self._find_entry(key)
        return default if entry is None else entry.value

    def remove(self, key):
        """Delete `key` and return its value. Raises KeyError if missing. Average O(1)."""
        index = self._bucket_index(key)
        previous = None
        entry = self._buckets[index]
        while entry is not None:
            if entry.key == key:
                if previous is None:
                    self._buckets[index] = entry.next  # it was first in the chain
                else:
                    previous.next = entry.next  # unlink it from the middle
                self._size -= 1
                return entry.value
            previous, entry = entry, entry.next
        raise KeyError(key)

    def contains(self, key):
        return self._find_entry(key) is not None

    def _resize(self, new_capacity):
        """Make a bigger bucket row and move every entry into its new bucket.

        Each entry's bucket can change, because the index depends on the
        number of buckets. This costs O(n), but it happens rarely (only when
        the size doubles), so on average each put is still O(1). This is called
        "amortized" O(1).
        """
        old_buckets = self._buckets
        self._buckets = [None] * new_capacity
        for entry in old_buckets:
            while entry is not None:
                next_entry = entry.next
                index = self._bucket_index(entry.key, new_capacity)
                entry.next = self._buckets[index]  # reuse the same entry object
                self._buckets[index] = entry
                entry = next_entry

    # ---------- looping over the map ----------

    def keys(self):
        for entry in self._buckets:
            while entry is not None:
                yield entry.key
                entry = entry.next

    def values(self):
        for key in self.keys():
            yield self.get(key)

    def items(self):
        for entry in self._buckets:
            while entry is not None:
                yield entry.key, entry.value
                entry = entry.next

    # ---------- make it feel like a dict ----------

    def __setitem__(self, key, value):
        self.put(key, value)

    def __getitem__(self, key):
        entry = self._find_entry(key)
        if entry is None:
            raise KeyError(key)
        return entry.value

    def __delitem__(self, key):
        self.remove(key)

    def __contains__(self, key):
        return self.contains(key)

    def __len__(self):
        return self._size

    def __iter__(self):
        return self.keys()

    def capacity(self):
        """How many buckets we currently have (useful to watch resizing)."""
        return len(self._buckets)

    def __repr__(self):
        inside = ", ".join(f"{k!r}: {v!r}" for k, v in self.items())
        return "HashMap({" + inside + "})"
