class QueueNode:
    def __init__(self, data):
        self.data = data
        self.next = None


class InterviewQueue:
    def __init__(self):
        self.front = None
        self.rear = None

    # Add question to queue
    def enqueue(self, data):

        new_node = QueueNode(data)

        if self.rear is None:

            self.front = new_node
            self.rear = new_node

            return

        self.rear.next = new_node
        self.rear = new_node

    # Remove question from queue
    def dequeue(self):

        if self.front is None:
            return None

        data = self.front.data

        self.front = self.front.next

        if self.front is None:
            self.rear = None

        return data

    # View next question
    def peek(self):

        if self.front is None:
            return None

        return self.front.data

    # Display all questions
    def display(self):

        questions = []

        current = self.front

        while current is not None:

            questions.append(current.data)

            current = current.next

        return questions