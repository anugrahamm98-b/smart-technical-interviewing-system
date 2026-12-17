# ==================================================
# BINARY TREE
# ==================================================

class TreeNode:

    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None


class BinaryTree:

    def __init__(self):
        self.root = None

    # Insert node
    def insert(self, data):

        new_node = TreeNode(data)

        if self.root is None:
            self.root = new_node
            return

        queue = [self.root]

        while queue:

            current = queue.pop(0)

            if current.left is None:
                current.left = new_node
                return

            else:
                queue.append(current.left)

            if current.right is None:
                current.right = new_node
                return

            else:
                queue.append(current.right)

    # Preorder
    def preorder(self, node=None, result=None):

        if result is None:
            result = []

        if node is None:
            node = self.root

        if node is not None:

            result.append(node.data)

            if node.left:
                self.preorder(node.left, result)

            if node.right:
                self.preorder(node.right, result)

        return result

    # Inorder
    def inorder(self, node=None, result=None):

        if result is None:
            result = []

        if node is None:
            node = self.root

        if node is not None:

            if node.left:
                self.inorder(node.left, result)

            result.append(node.data)

            if node.right:
                self.inorder(node.right, result)

        return result

    # Postorder
    def postorder(self, node=None, result=None):

        if result is None:
            result = []

        if node is None:
            node = self.root

        if node is not None:

            if node.left:
                self.postorder(node.left, result)

            if node.right:
                self.postorder(node.right, result)

            result.append(node.data)

        return result


# ==================================================
# BINARY SEARCH TREE
# ==================================================

class BSTNode:

    def __init__(self, data):
        self.data = data
        self.left = None
        self.right = None


class BinarySearchTree:

    def __init__(self):
        self.root = None

    # Insert
    def insert(self, data):

        self.root = self._insert(self.root, data)

    def _insert(self, node, data):

        if node is None:
            return BSTNode(data)

        if data < node.data:
            node.left = self._insert(node.left, data)

        elif data > node.data:
            node.right = self._insert(node.right, data)

        return node

    # Search
    def search(self, data):

        current = self.root

        while current is not None:

            if data == current.data:
                return True

            elif data < current.data:
                current = current.left

            else:
                current = current.right

        return False

    # Inorder traversal
    def inorder(self, node=None, result=None):

        if result is None:
            result = []

        if node is None:
            node = self.root

        if node is not None:

            if node.left:
                self.inorder(node.left, result)

            result.append(node.data)

            if node.right:
                self.inorder(node.right, result)

        return result