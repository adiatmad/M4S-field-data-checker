from similarity import ratio, token_sort_ratio


def test_same_numbers_as_rapidfuzz():
    # Values from rapidfuzz 4.0.1, so the package isn't needed.
    assert round(ratio("maria da costa", "maria de costa"), 4) == 92.8571
    assert round(token_sort_ratio("costa maria", "maria costa"), 4) == 100
    assert round(token_sort_ratio("joao soares", "joao soarez"), 4) == 90.9091
    assert ratio("", "") == 100 and ratio("a", "") == 0
