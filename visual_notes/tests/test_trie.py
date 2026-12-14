import random

from dsa.trie import Trie

WORDS = ["car", "cat", "cart", "dog"]  # the trie drawn at the top of trie.py


def test_empty_trie():
    t = Trie()
    assert len(t) == 0
    assert not t.search("a")
    assert not t.starts_with("a")
    assert t.words_with_prefix() == []
    assert t.longest_common_prefix() == ""
    assert t.delete("a") is False


def test_insert_and_search():
    t = Trie(WORDS)
    assert len(t) == 4
    for w in WORDS:
        assert w in t
    # prefixes that are not whole words are NOT found by search
    assert not t.search("ca")
    assert not t.search("do")
    assert not t.search("cars")


def test_duplicate_insert():
    t = Trie(WORDS)
    assert t.insert("cat") is False
    assert len(t) == 4
    assert t.count_prefix("ca") == 3


def test_starts_with_and_count():
    t = Trie(WORDS)
    assert t.starts_with("ca") and t.starts_with("d") and t.starts_with("")
    assert not t.starts_with("x")
    assert t.count_prefix("car") == 2
    assert t.count_prefix("") == 4
    assert t.count_prefix("z") == 0


def test_autocomplete():
    t = Trie(WORDS)
    assert t.words_with_prefix("ca") == ["car", "cart", "cat"]
    assert t.words_with_prefix("car") == ["car", "cart"]
    assert t.words_with_prefix("q") == []
    assert t.words_with_prefix() == sorted(WORDS)


def test_delete_word_that_is_prefix_of_another():
    t = Trie(WORDS)
    assert t.delete("car")
    assert "car" not in t
    assert "cart" in t  # longer word must survive
    assert t.count_prefix("car") == 1


def test_delete_prunes_unused_branch():
    t = Trie(WORDS)
    assert t.delete("dog")
    assert "d" not in list(t.root.children.keys())  # whole d-o-g branch is gone
    assert t.delete("cart")
    assert t.words_with_prefix() == ["car", "cat"]


def test_delete_missing_or_prefix_only():
    t = Trie(WORDS)
    assert t.delete("ca") is False  # a prefix, not a stored word
    assert t.delete("zebra") is False
    assert len(t) == 4


def test_empty_string_word():
    t = Trie()
    t.insert("")
    assert "" in t and len(t) == 1
    assert t.delete("")
    assert "" not in t and len(t) == 0


def test_longest_common_prefix():
    """LeetCode 14 style."""
    assert Trie(["flower", "flow", "flight"]).longest_common_prefix() == "fl"
    assert Trie(["dog", "racecar", "car"]).longest_common_prefix() == ""
    assert Trie(["interview", "internet", "interval"]).longest_common_prefix() == "inter"
    assert Trie(["ab", "abc"]).longest_common_prefix() == "ab"  # stops where a word ends
    assert Trie(["solo"]).longest_common_prefix() == "solo"


def test_unicode_letters():
    t = Trie(["नमस्ते", "नमक", "café"])
    assert t.count_prefix("नम") == 2
    assert "café" in t


def test_random_against_python_set():
    random.seed(8)
    t, expected = Trie(), set()
    for _ in range(2000):
        word = "".join(random.choice("abc") for _ in range(random.randint(0, 4)))
        if random.random() < 0.6:
            assert t.insert(word) == (word not in expected)
            expected.add(word)
        else:
            assert t.delete(word) == (word in expected)
            expected.discard(word)
        assert len(t) == len(expected)
    assert t.words_with_prefix() == sorted(expected)
    for p in ["", "a", "ab", "ca", "bbb"]:
        assert t.count_prefix(p) == sum(w.startswith(p) for w in expected)
