# ==================================================
# PHASE 3 - SEARCHING AND SORTING
# ==================================================


# ==================================================
# LINEAR SEARCH
# ==================================================

def linear_search(data, target):

    for i in range(len(data)):

        if data[i] == target:
            return i

    return -1


# ==================================================
# BINARY SEARCH
# ==================================================

def binary_search(data, target):

    low = 0
    high = len(data) - 1

    while low <= high:

        mid = (low + high) // 2

        if data[mid] == target:
            return mid

        elif data[mid] < target:
            low = mid + 1

        else:
            high = mid - 1

    return -1


# ==================================================
# BUBBLE SORT
# ==================================================

def bubble_sort(data):

    arr = data.copy()

    n = len(arr)

    for i in range(n):

        for j in range(0, n - i - 1):

            if arr[j] > arr[j + 1]:

                arr[j], arr[j + 1] = arr[j + 1], arr[j]

    return arr


# ==================================================
# INSERTION SORT
# ==================================================

def insertion_sort(data):

    arr = data.copy()

    for i in range(1, len(arr)):

        key = arr[i]

        j = i - 1

        while j >= 0 and arr[j] > key:

            arr[j + 1] = arr[j]

            j -= 1

        arr[j + 1] = key

    return arr