import re
from typing import Optional


def clean_and_validate_products(raw_products: list[dict]) -> list[dict]:
    pattern = re.compile(r"^[Pp]\d{3}$")
    cleaned = []
    seen = set()
    for raw in raw_products:
        code = raw["product_code"].strip().upper()
        if not pattern.match(code):
            continue
        if code in seen:
            continue
        seen.add(code)
        cleaned.append({
            "product_code": code,
            "name": raw["name"],
            "price": raw["price"],
            "stock": raw["stock"],
            "status": raw["status"]
        })
    return cleaned


def binary_search_product(products: list[dict], target_code: str) -> Optional[dict]:
    target = target_code.strip().upper()
    left, right = 0, len(products) - 1
    while left <= right:
        mid = (left + right) // 2
        mid_code = products[mid]["product_code"]
        if mid_code == target:
            return products[mid]
        elif mid_code < target:
            left = mid + 1
        else:
            right = mid - 1
    return None


def sort_products_by_price_desc(products: list[dict]) -> list[dict]:
    if len(products) <= 1:
        return products[:]

    def merge_sort(arr: list[dict]) -> list[dict]:
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = merge_sort(arr[:mid])
        right = merge_sort(arr[mid:])
        return _merge(left, right)

    def _merge(left: list[dict], right: list[dict]) -> list[dict]:
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i]["price"] >= right[j]["price"]:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result

    return merge_sort(products)


def analyze_order_stats(orders: list[dict]) -> dict:
    completed = [o for o in orders if o["status"] == "COMPLETED"]
    total_revenue = sum(o["amount"] for o in completed)
    max_order = max(completed, key=lambda o: o["amount"]) if completed else None
    return {
        "total_revenue": total_revenue,
        "max_order": max_order
    }