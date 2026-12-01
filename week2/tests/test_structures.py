import unittest

from week2.dsa.structures import BinarySearchTree, HashMap, LinkedList, Queue, Stack


class StructureTests(unittest.TestCase):
    def test_stack(self):
        stack = Stack()
        self.assertTrue(stack.is_empty())
        with self.assertRaises(IndexError):
            stack.pop()
        stack.push(1)
        stack.push(2)
        self.assertEqual(stack.peek(), 2)
        self.assertEqual(stack.pop(), 2)
        self.assertEqual(len(stack), 1)

    def test_queue(self):
        queue = Queue()
        with self.assertRaises(IndexError):
            queue.dequeue()
        queue.enqueue("first")
        queue.enqueue("second")
        self.assertEqual(queue.dequeue(), "first")
        self.assertEqual(len(queue), 1)

    def test_linked_list(self):
        linked = LinkedList()
        linked.append(10)
        linked.append(20)
        self.assertTrue(linked.find(20))
        self.assertFalse(linked.find(99))
        self.assertTrue(linked.remove(10))
        self.assertFalse(linked.remove(99))
        self.assertEqual(linked.to_list(), [20])
        self.assertEqual(len(linked), 1)

    def test_binary_search_tree(self):
        tree = BinarySearchTree()
        for value in [5, 3, 7, 2, 4]:
            tree.insert(value)
        self.assertTrue(tree.contains(4))
        self.assertFalse(tree.contains(9))
        self.assertEqual(tree.inorder(), [2, 3, 4, 5, 7])

    def test_hash_map(self):
        mapping = HashMap(2)
        mapping.put("a", 1)
        mapping.put("b", 2)
        mapping.put("a", 3)
        self.assertEqual(mapping.get("a"), 3)
        self.assertEqual(len(mapping), 2)
        mapping.remove("b")
        self.assertEqual(len(mapping), 1)
        with self.assertRaises(KeyError):
            mapping.get("missing")
        with self.assertRaises(KeyError):
            mapping.remove("missing")
        with self.assertRaises(ValueError):
            HashMap(0)
