import random

import pytest

from dsa.bst import BinarySearchTree

KEYS = [8, 3, 10, 1, 6, 14, 4, 7, 13]  # the tree drawn at the top of bst.py


@pytest.fixture
def tree():
    return BinarySearchTree(KEYS)


def test_empty_tree():
    t = BinarySearchTree()
    assert len(t) == 0 and t.is_empty()
    assert t.inorder() == [] and t.preorder() == [] and t.postorder() == []
    assert t.level_order() == []
    assert t.height() == 0
    assert 5 not in t
    with pytest.raises(ValueError):
        t.find_min()
    with pytest.raises(ValueError):
        t.find_max()
    assert t.delete(5) is False


def test_insert_and_contains(tree):
    assert len(tree) == 9
    for k in KEYS:
        assert k in tree
    for k in [0, 2, 5, 9, 15]:
        assert k not in tree


def test_duplicates_ignored(tree):
    assert tree.insert(6) is False
    assert len(tree) == 9


def test_min_max(tree):
    assert tree.find_min() == 1
    assert tree.find_max() == 14


def test_traversals(tree):
    assert tree.inorder() == [1, 3, 4, 6, 7, 8, 10, 13, 14]
    assert tree.preorder() == [8, 3, 1, 6, 4, 7, 10, 14, 13]
    assert tree.postorder() == [1, 4, 7, 6, 3, 13, 14, 10, 8]
    assert tree.level_order() == [[8], [3, 10], [1, 6, 14], [4, 7, 13]]
    assert tree.height() == 4
    assert list(tree) == tree.inorder()


def test_delete_leaf(tree):
    assert tree.delete(4)
    assert tree.inorder() == [1, 3, 6, 7, 8, 10, 13, 14]


def test_delete_one_child(tree):
    assert tree.delete(14)  # 14 has only a left child (13)
    assert tree.inorder() == [1, 3, 4, 6, 7, 8, 10, 13]
    assert tree.root.right.right.key == 13


def test_delete_two_children(tree):
    assert tree.delete(3)  # successor of 3 is 4
    assert tree.inorder() == [1, 4, 6, 7, 8, 10, 13, 14]
    assert tree.root.left.key == 4
    assert tree.is_valid()


def test_delete_root_until_empty(tree):
    for _ in range(len(KEYS)):
        root_key = tree.root.key
        assert tree.delete(root_key)
        assert root_key not in tree
        assert tree.is_valid()
    assert tree.root is None and len(tree) == 0


def test_delete_missing(tree):
    assert tree.delete(99) is False
    assert len(tree) == 9


def test_kth_smallest(tree):
    assert [tree.kth_smallest(k) for k in range(1, 10)] == sorted(KEYS)
    with pytest.raises(IndexError):
        tree.kth_smallest(0)
    with pytest.raises(IndexError):
        tree.kth_smallest(10)


def test_sorted_input_makes_a_tall_tree_but_still_works():
    t = BinarySearchTree(range(3000))  # would break a recursive version
    assert t.height() == 3000
    assert t.inorder() == list(range(3000))
    assert t.delete(1500)
    assert 1500 not in t and len(t) == 2999


def test_random_against_python_set():
    random.seed(5)
    t, expected = BinarySearchTree(), set()
    for _ in range(2000):
        k = random.randint(0, 200)
        if random.random() < 0.6:
            assert t.insert(k) == (k not in expected)
            expected.add(k)
        else:
            assert t.delete(k) == (k in expected)
            expected.discard(k)
        assert len(t) == len(expected)
    assert t.inorder() == sorted(expected)
    assert t.is_valid()


def test_validate_bst_problem():
    """LeetCode 98 style: a tree is a valid BST iff in-order visit is strictly increasing."""
    t = BinarySearchTree([5, 1, 4, 3, 6])
    assert t.is_valid()
    t.root.left.key = 99  # break the rule on purpose
    assert not t.is_valid()
