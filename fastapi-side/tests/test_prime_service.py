from app.services.prime_service import build_ranges, count_primes, is_prime


def test_is_prime_edge_cases() -> None:
    assert is_prime(0) is False
    assert is_prime(1) is False
    assert is_prime(2) is True
    assert is_prime(3) is True
    assert is_prime(4) is False
    assert is_prime(9) is False
    assert is_prime(17) is True


def test_count_primes_matches_known_value() -> None:
    assert count_primes(1, 10) == 4


def test_build_ranges_covers_full_domain_without_overlap() -> None:
    ranges = build_ranges(10, 3)

    assert ranges == [(1, 3), (4, 6), (7, 10)]

    covered = [n for start, end in ranges for n in range(start, end + 1)]
    assert covered == list(range(1, 11))
