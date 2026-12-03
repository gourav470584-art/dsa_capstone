"""Phase 2a - Parcel prioritisation.
Merge sort (O(n log n), stable) is the chosen algorithm. Insertion sort is kept
only so the benchmark can show why O(n^2) sorts are a poor choice."""


def parcel_key(p):
    # earliest deadline first, then higher priority first, then lighter parcel
    return (p.deadline, -p.priority, p.weight)


def merge_sort(items, key=parcel_key):
    if len(items) <= 1:
        return list(items)
    mid = len(items) // 2
    left, right = merge_sort(items[:mid], key), merge_sort(items[mid:], key)
    out, i, j = [], 0, 0
    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            out.append(left[i]); i += 1
        else:
            out.append(right[j]); j += 1
    out.extend(left[i:]); out.extend(right[j:])
    return out


def insertion_sort(items, key=parcel_key):
    a = list(items)
    for i in range(1, len(a)):
        cur, j = a[i], i - 1
        while j >= 0 and key(a[j]) > key(cur):
            a[j + 1] = a[j]; j -= 1
        a[j + 1] = cur
    return a
