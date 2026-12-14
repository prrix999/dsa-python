import random

import pytest

from dsa.hash_map import HashMap


def test_put_and_get():
    m = HashMap()
    m.put("apple", 3)
    m["banana"] = 5
    assert m.get("apple") == 3
    assert m["banana"] == 5
    assert len(m) == 2


def test_update_existing_key_keeps_size():
    m = HashMap()
    m["x"] = 1
    m["x"] = 2
    assert m["x"] == 2
    assert len(m) == 1


def test_missing_key():
    m = HashMap()
    assert m.get("nope") is None
    assert m.get("nope", 0) == 0
    assert "nope" not in m
    with pytest.raises(KeyError):
        m["nope"]
    with pytest.raises(KeyError):
        m.remove("nope")


def test_none_value_is_still_present():
    m = HashMap()
    m["k"] = None
    assert "k" in m
    assert m["k"] is None


def test_remove():
    m = HashMap()
    m["a"] = 1
    m["b"] = 2
    assert m.remove("a") == 1
    del m["b"]
    assert len(m) == 0
    assert "a" not in m and "b" not in m


class SameHash:
    """Every instance hashes to 42, so they all collide in one bucket."""

    def __init__(self, name):
        self.name = name

    def __hash__(self):
        return 42

    def __eq__(self, other):
        return isinstance(other, SameHash) and self.name == other.name


def test_collisions_are_chained_correctly():
    m = HashMap(capacity=4)
    keys = [SameHash(n) for n in "abcde"]
    for i, k in enumerate(keys):
        m[k] = i
    for i, k in enumerate(keys):
        assert m[k] == i
    # remove from the middle, front and back of one chain
    m.remove(SameHash("c"))
    m.remove(SameHash("a"))
    m.remove(SameHash("e"))
    assert sorted(k.name for k in m) == ["b", "d"]
    assert m[SameHash("d")] == 3


def test_grows_when_too_full():
    m = HashMap(capacity=4)
    for i in range(100):
        m[i] = i * i
    assert m.capacity() > 4
    assert len(m) / m.capacity() <= 0.75
    for i in range(100):
        assert m[i] == i * i


def test_keys_values_items():
    m = HashMap()
    for k, v in [("a", 1), ("b", 2), ("c", 3)]:
        m[k] = v
    assert sorted(m.keys()) == ["a", "b", "c"]
    assert sorted(m.values()) == [1, 2, 3]
    assert sorted(m.items()) == [("a", 1), ("b", 2), ("c", 3)]
    assert sorted(m) == ["a", "b", "c"]


def test_mixed_key_types():
    m = HashMap()
    m[1] = "int"
    m["1"] = "str"
    m[(1, 2)] = "tuple"
    m[-7] = "negative"
    assert (m[1], m["1"], m[(1, 2)], m[-7]) == ("int", "str", "tuple", "negative")


def test_bad_capacity():
    with pytest.raises(ValueError):
        HashMap(capacity=0)


def test_matches_dict_on_random_operations():
    random.seed(2)
    m, expected = HashMap(), {}
    for _ in range(3000):
        key = random.randint(0, 300)
        op = random.random()
        if op < 0.6:
            m[key] = op
            expected[key] = op
        elif op < 0.9:
            if key in expected:
                assert m.remove(key) == expected.pop(key)
            else:
                with pytest.raises(KeyError):
                    m.remove(key)
        else:
            assert m.get(key) == expected.get(key)
        assert len(m) == len(expected)
    assert sorted(m.items()) == sorted(expected.items())


def test_two_sum_with_hash_map():
    """LeetCode 1 style: find two indexes whose numbers add to target, in O(n)."""

    def two_sum(nums, target):
        seen = HashMap()  # number -> index where we saw it
        for i, n in enumerate(nums):
            if target - n in seen:
                return [seen[target - n], i]
            seen[n] = i
        return []

    assert two_sum([2, 7, 11, 15], 9) == [0, 1]
    assert two_sum([3, 2, 4], 6) == [1, 2]
    assert two_sum([1, 2], 10) == []
