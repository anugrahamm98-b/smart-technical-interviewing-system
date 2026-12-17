class StackNode:
    def __init__(self, data):
        self.data = data
        self.next = None


class AnswerStack:
    def __init__(self):
        self.top = None

    # Add answer to stack
    def push(self, data):

        new_node = StackNode(data)

        new_node.next = self.top

        self.top = new_node

    # Remove answer from stack
    def pop(self):

        if self.top is None:
            return None

        data = self.top.data

        self.top = self.top.next

        return data

    # View top answer
    def peek(self):

        if self.top is None:
            return None

        return self.top.data

    # Display all answers
    def display(self):

        attempts = []

        current = self.top

        while current is not None:

            attempts.append(current.data)

            current = current.next

        return attempts