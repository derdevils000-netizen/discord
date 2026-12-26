"""차량세 계산 봇에서 분리한 연료 분류 예제."""
import json
import re


def classify_by_keyword(raw_fuel):
    fuel = str(raw_fuel).lower()
    codes = set(re.findall(r"[a-z]+", fuel))
    if "수소" in fuel or codes & {"hydrogen", "fcev"}:
        return "수소"
    if "하이브리드" in fuel or codes & {"hybrid", "hev", "phev"}:
        return "하이브리드"
    if "전기" in fuel or "일렉트릭" in fuel or codes & {"ev", "electric"}:
        return "전기"
    return "내연기관"


async def normalize_fuel(raw_fuel, generate_with_fallback):
    """Gemini를 이용해 입력된 연료 표현을 차량세 계산용 표준값으로 변환한다."""

    if not raw_fuel:
        return "내연기관"

    prompt = f"""
다음 차량의 연료 종류를 판별해줘.

입력:
{raw_fuel}

반드시 아래 4개 중 정확히 하나만 선택해야 한다.
- 전기
- 수소
- 하이브리드
- 내연기관

판정 규칙:
- 전기차, EV, 일렉트릭 등 → 전기
- 수소차, hydrogen, FCEV 등 → 수소
- 하이브리드, HEV, PHEV 등 → 하이브리드
- 휘발유, 가솔린, gasoline, 경유, 디젤, LPG, 가스차 등 → 내연기관
- 애매하거나 알 수 없는 경우 → 내연기관

반드시 JSON만 출력:
{{"fuel": "전기"}}
"""

    response, model_name = await generate_with_fallback(prompt, tier="lite")

    if response is None:
        return classify_by_keyword(raw_fuel)

    try:
        text = response.text.strip()

        # 혹시 ```json ... ``` 형태로 반환될 경우 제거
        if text.startswith("```"):
            text = text.replace("```json", "").replace("```", "").strip()

        data = json.loads(text)
        fuel = data.get("fuel")

        if fuel in ("전기", "수소", "하이브리드", "내연기관"):
            return fuel

    except Exception as e:
        print(f"[Gemini] 연료 판별 결과 파싱 실패: {e}")

    return classify_by_keyword(raw_fuel)
