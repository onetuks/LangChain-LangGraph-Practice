```python
import openai
import json

# 글로벌 변수 혹은 복잡하게 전달되는 상태값들 (관리가 어려움)
booking_context = {
    "room": "대회의실",
    "time": 14,
    "attempts": 0
}

def run_reservation_flow():
    client = openai.OpenAI(api_key="YOUR_KEY")
    
    # 1. 하드코딩된 프롬프트와 비즈니스 로직의 혼재
    # 모델을 바꾸고 싶다면 이 문자열들을 다 찾아내야 함
    prompt = f"사용자가 {booking_context['time']}시에 {booking_context['room']} 예약을 원해. " \
             f"현재 DB 상태는 14시는 마감이고 15, 16시는 비어있어. 예약 가능 여부를 판단해줘."

    print("--- LLM 요청 시작 ---")
    
    # 2. 수동 API 호출 및 파라미터 관리 (추상화 부재)
    response = client.chat.completions.create(
        model="gpt-4o",
        messages=[{"role": "user", "content": prompt}],
        # JSON 출력을 위해 억지로 설정하는 로직들
        response_format={"type": "json_object"} 
    )

    # 3. 불안정한 출력 파싱 (에러 발생 가능성 높음)
    # Output Parser가 없어서 직접 결과값의 형태를 예측하고 뜯어야 함
    res_content = json.loads(response.choices[0].message.content)
    
    # 4. 복잡한 If-Else 분기 (순환 구조를 억지로 코드로 구현)
    if res_content.get("available") == True:
        print(f"결과: {booking_context['time']}시 예약 성공!")
    else:
        # 실패했을 때 다시 시도하는 로직을 '루프'나 '재귀'로 짜야 함
        # 로직이 조금만 복잡해져도 코드가 옆으로 길어지는 '장풍 코드'가 됨
        print("예약 실패. 대안을 찾는 중...")
        
        # 5. 상태 업데이트를 수동으로 관리 (State 유실 위험)
        booking_context['attempts'] += 1
        
        if booking_context['attempts'] < 2:
            # 대안 정보를 다시 프롬프트에 넣어서 재호출 (비효율적인 반복)
            new_prompt = f"14시는 안 된대. {res_content.get('alternatives')} 중 하나를 골라줘."
            # ... 여기서 또 대화 로직이 반복됨 (무한 루프 위험)
            print(f"AI의 제안: {res_content.get('alternatives')}시는 어떠신가요?")
        else:
            print("재시도 횟수 초과.")

run_reservation_flow()
```