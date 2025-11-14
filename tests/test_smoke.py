from tools.spacex_client import count_launches_by_year

def test_count_type():
    c = count_launches_by_year(2020)
    assert isinstance(c, int)
