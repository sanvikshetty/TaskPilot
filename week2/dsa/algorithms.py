def linear_search(items, target):
    for index, item in enumerate(items):
        if item == target:
            return index
    return -1


def binary_search(items, target):
    low, high = 0, len(items) - 1
    while low <= high:
        middle = (low + high) // 2
        if items[middle] == target:
            return middle
        if items[middle] < target:
            low = middle + 1
        else:
            high = middle - 1
    return -1


def bubble_sort(items):
    result = list(items)
    for end in range(len(result) - 1, 0, -1):
        swapped = False
        for index in range(end):
            if result[index] > result[index + 1]:
                result[index], result[index + 1] = result[index + 1], result[index]
                swapped = True
        if not swapped:
            break
    return result


def merge_sort(items):
    if len(items) < 2:
        return list(items)
    middle = len(items) // 2
    left, right = merge_sort(items[:middle]), merge_sort(items[middle:])
    merged = []
    while left and right:
        merged.append(left.pop(0) if left[0] <= right[0] else right.pop(0))
    return merged + left + right


def factorial(number):
    if number < 0:
        raise ValueError("Factorial is not defined for negative numbers.")
    return 1 if number < 2 else number * factorial(number - 1)


def fibonacci(number):
    if number < 0:
        raise ValueError("Position must not be negative.")
    previous, current = 0, 1
    for _ in range(number):
        previous, current = current, previous + current
    return previous


def climbing_stairs(steps):
    if steps < 0:
        raise ValueError("Steps must not be negative.")
    one, two = 1, 1
    for _ in range(steps):
        one, two = two, one + two
    return one


def coin_change(coins, amount):
    if amount < 0 or any(coin <= 0 for coin in coins):
        raise ValueError("Amount must be non-negative and coins must be positive.")
    best = [amount + 1] * (amount + 1)
    best[0] = 0
    for total in range(1, amount + 1):
        for coin in coins:
            if coin <= total:
                best[total] = min(best[total], best[total - coin] + 1)
    return best[amount] if best[amount] <= amount else -1


def longest_increasing_subsequence(items):
    if not items:
        return 0
    lengths = [1] * len(items)
    for index in range(len(items)):
        for previous in range(index):
            if items[previous] < items[index]:
                lengths[index] = max(lengths[index], lengths[previous] + 1)
    return max(lengths)


def is_palindrome(text):
    cleaned = "".join(character.lower() for character in text if character.isalnum())
    return cleaned == cleaned[::-1]
