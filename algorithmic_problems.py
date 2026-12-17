
# ==========================================
# PHASE 4: BASIC ALGORITHMIC PROBLEM SOLVING
# ==========================================


# 1. GREEDY ALGORITHM
# Select activities that do not overlap.
def greedy_activity_selection(activities):

    sorted_activities = sorted(
        activities,
        key=lambda activity: activity["end"]
    )

    selected = []
    last_end = -1

    for activity in sorted_activities:

        if activity["start"] >= last_end:
            selected.append(activity)
            last_end = activity["end"]

    return selected


# 2. DYNAMIC PROGRAMMING
# Select questions with the highest total score
# without exceeding the available time.
def knapsack_questions(items, capacity):

    n = len(items)

    dp = [
        [0] * (capacity + 1)
        for _ in range(n + 1)
    ]

    for i in range(1, n + 1):

        time_needed = items[i - 1]["time"]
        score = items[i - 1]["score"]

        for remaining_time in range(capacity + 1):

            dp[i][remaining_time] = dp[i - 1][remaining_time]

            if time_needed <= remaining_time:

                dp[i][remaining_time] = max(
                    dp[i - 1][remaining_time],
                    score + dp[i - 1][remaining_time - time_needed]
                )

    # Reconstruct the selected questions.
    selected = []
    remaining_time = capacity

    for i in range(n, 0, -1):

        if dp[i][remaining_time] != dp[i - 1][remaining_time]:

            item = items[i - 1]
            selected.append(item)
            remaining_time -= item["time"]

    selected.reverse()

    return selected, dp[n][capacity]


# 3. BACKTRACKING
# Solve the N-Queens puzzle.
def solve_n_queens(n=4):

    solutions = []
    positions = []

    def place_queen(row):

        if row == n:
            solutions.append(positions.copy())
            return

        for col in range(n):

            safe = True

            for previous_row in range(row):

                previous_col = positions[previous_row]

                same_column = previous_col == col

                same_diagonal = (
                    abs(previous_col - col)
                    == abs(previous_row - row)
                )

                if same_column or same_diagonal:
                    safe = False
                    break

            if safe:
                positions.append(col)
                place_queen(row + 1)
                positions.pop()

    place_queen(0)

    # Convert column positions into displayable board rows.
    boards = []

    for solution in solutions:

        board = []

        for col in solution:
            board.append(
                "." * col + "Q" + "." * (n - col - 1)
            )

        boards.append(board)

    return boards