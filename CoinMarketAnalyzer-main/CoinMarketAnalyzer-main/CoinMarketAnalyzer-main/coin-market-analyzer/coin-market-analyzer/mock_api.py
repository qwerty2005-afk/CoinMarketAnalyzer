import random
from typing import List

def fetch_prices_mock(coin: str) -> List[float]:
    """Zwraca losowe ceny jako dane testowe (sandbox)"""
    offers = random.randint(3, 10)
    return [round(random.uniform(50, 300), 2) for _ in range(offers)]
