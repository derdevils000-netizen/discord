import unittest
from types import SimpleNamespace

from fuel import classify_by_keyword, normalize_fuel


class FuelTests(unittest.IsolatedAsyncioTestCase):
    def test_keywords(self):
        cases = {
            "EV": "전기", "전기차": "전기", "FCEV": "수소",
            "HEV": "하이브리드", "PHEV": "하이브리드", "LPG": "내연기관",
        }
        for value, expected in cases.items():
            with self.subTest(value=value):
                self.assertEqual(classify_by_keyword(value), expected)

    async def test_response(self):
        async def generate(prompt, tier):
            return SimpleNamespace(text='{"fuel":"수소"}'), "mock"

        self.assertEqual(await normalize_fuel("미상", generate), "수소")

    async def test_fallback(self):
        for text in (None, "invalid", '{"fuel":"기타"}'):
            async def generate(prompt, tier):
                return (None if text is None else SimpleNamespace(text=text)), "mock"

            with self.subTest(text=text):
                self.assertEqual(await normalize_fuel("PHEV", generate), "하이브리드")
