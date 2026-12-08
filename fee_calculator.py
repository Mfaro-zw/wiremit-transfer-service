def calculate_fee(amount):
    """Calculate transfer fee: 3% of amount, minimum $2.00"""
    percentage_fee = amount * 0.03
    final_fee = max(percentage_fee, 2.00)
    return final_fee


if __name__ == "__main__":
    # Quick tests to verify it works correctly
    print(f"$100 → Fee: ${calculate_fee(100):.2f}")   # Should be $3.00
    print(f"$50  → Fee: ${calculate_fee(50):.2f}")    # Should be $2.00 (minimum)
    print(f"$500 → Fee: ${calculate_fee(500):.2f}")   # Should be $15.00
