class Node:
    def __init__(self, data):
        self.data = data
        self.next = None


class LinkedList:
    def __init__(self):
        self.head = None

    # Insert a new user
    def insert(self, data):

        new_node = Node(data)

        if self.head is None:
            self.head = new_node
            return

        current = self.head

        while current.next is not None:
            current = current.next

        current.next = new_node

    # Search for a user
    def search(self, username):

        current = self.head

        while current is not None:

            if current.data["username"] == username:
                return current.data

            current = current.next

        return None

    # Delete a user
    def delete(self, username):

        current = self.head
        previous = None

        while current is not None:

            if current.data["username"] == username:

                if previous is None:
                    self.head = current.next
                else:
                    previous.next = current.next

                return True

            previous = current
            current = current.next

        return False

    # Traverse all users
    def traverse(self):

        users = []

        current = self.head

        while current is not None:

            users.append(current.data)

            current = current.next

        return users