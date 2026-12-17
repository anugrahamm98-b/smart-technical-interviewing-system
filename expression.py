def check_expression(expression):

    stack = []

    brackets = {
        ")": "(",
        "]": "[",
        "}": "{"
    }

    for character in expression:

        if character in "([{":

            stack.append(character)

        elif character in ")]}":

            if len(stack) == 0:
                return False

            if stack.pop() != brackets[character]:
                return False

    return len(stack) == 0