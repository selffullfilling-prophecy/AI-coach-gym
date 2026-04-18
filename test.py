def count_match_pairings(n):
    """
    Quy hoạch động: Đếm số cách ghép cặp n đội thành các trận đấu.

    Với n đội (n chẵn), số cách ghép cặp thành n/2 trận đấu là:
        dp[0] = 1  (không có đội nào → 1 cách: không làm gì)
        dp[2] = 1  (2 đội → 1 trận)
        dp[n] = (n - 1) * dp[n - 2]

    Giải thích: Đội thứ nhất có (n-1) lựa chọn đối thủ,
    sau khi ghép xong thì còn (n-2) đội → dp[n-2] cách ghép.

    Args:
        n: Số đội (phải là số chẵn không âm).

    Returns:
        Số cách ghép cặp các đội thành trận đấu.

    Raises:
        ValueError: Nếu n là số lẻ hoặc âm.
    """
    if n < 0 or n % 2 != 0:
        raise ValueError("Số đội phải là số chẵn không âm")

    # Bảng DP: dp[i] = số cách ghép cặp i đội
    dp = [0] * (n + 1)
    dp[0] = 1  # Base case

    for i in range(2, n + 1, 2):
        dp[i] = (i - 1) * dp[i - 2]

    return dp[n]


def display_match_bracket(n):
    """
    Hiển thị một ví dụ cách ghép cặp trận đấu cho n đội.

    Args:
        n: Số đội (phải là số chẵn không âm).
    """
    if n < 2:
        print("Cần ít nhất 2 đội để tạo trận đấu.")
        return

    teams = list(range(1, n + 1))
    print(f"\n--- Ví dụ ghép cặp cho {n} đội ---")
    for i in range(0, len(teams), 2):
        match_num = i // 2 + 1
        print(f"  Trận {match_num}: Đội {teams[i]} vs Đội {teams[i + 1]}")


if __name__ == "__main__":
    # Tính số cách ghép cặp cho các số đội khác nhau
    print("=" * 45)
    print("  BÀI TOÁN GHÉP CẶP TRẬN ĐẤU (DP)")
    print("=" * 45)

    for num_teams in range(2, 12, 2):
        ways = count_match_pairings(num_teams)
        print(f"  {num_teams} đội → {ways} cách ghép cặp")

    print("-" * 45)

    # Ví dụ chi tiết với 6 đội
    n = 6
    total = count_match_pairings(n)
    print(f"\nVới {n} đội, tổng có {total} cách ghép cặp trận đấu.")
    display_match_bracket(n)

    # Ví dụ chi tiết với 8 đội (giải đấu lớn hơn)
    n = 8
    total = count_match_pairings(n)
    print(f"\nVới {n} đội, tổng có {total} cách ghép cặp trận đấu.")
    display_match_bracket(n)
