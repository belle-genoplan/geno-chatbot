import streamlit as st
import google.generativeai as genai
import json
import csv
from datetime import datetime
import os
from pathlib import Path

# 1. 설정
st.set_page_config(page_title="우리 회사 전용 챗봇", layout="centered")
st.title("🏢 고객지원 센터")

GOOGLE_API_KEY = st.secrets["GOOGLE_API_KEY"]
genai.configure(api_key=GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# 1. 파일 경로 설정 (현재 실행 중인 app.py 파일과 같은 폴더에 있는 knowledge.json 찾기)
# 이 방식은 Mac, Windows 어디서든 자동으로 경로를 계산합니다.
BASE_DIR = Path(__file__).parent
DATA_PATH = BASE_DIR / "knowledge.json"
LOG_PATH = BASE_DIR / "chat_stats.csv"

# 2. 지식 베이스(JSON) 로드 함수 정의
def load_knowledge():
    try:
        # 고정 경로 대신 위에서 정의한 DATA_PATH를 사용합니다.
        with open(DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        st.error(f"파일을 찾을 수 없습니다: {DATA_PATH}")
        return []
    except json.JSONDecodeError:
        st.error("JSON 파일 형식이 올바르지 않습니다.")
        return []

# 3. 실제 데이터 로드
knowledge_base = load_knowledge()


# 4. 채팅 기록 초기화
if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# 5. 로그 파일 저장
def save_chat_pair(question, answer):
    file_exists = LOG_PATH.exists()
    
    # 개행 문자 제거
    q_clean = question.replace("\n", " ").strip()
    a_clean = answer.replace("\n", " ").strip()
    
    with open(LOG_PATH, mode="a", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_ALL)
        if not file_exists:
            writer.writerow(["Time", "Question", "Answer"])
        
        writer.writerow([datetime.now().strftime("%Y-%m-%d %H:%M:%S"), q_clean, a_clean])


# 6. 질문 처리
if prompt := st.chat_input("궁금한 점을 물어보세요!"):
    # --- 1. 사용자 질문 처리 및 저장 ---
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    

    # --- 2. 지식 베이스 및 프롬프트 준비 ---
    with st.chat_message("assistant"):
        # 지식 베이스 텍스트 구성
        context_text = "다음은 우리 회사의 정보(Q&A)입니다:\n"
        for item in knowledge_base:
            context_text += f"질문: {item['question']}\n답변: {item['answer']}\n\n"

        full_prompt = f"""
        [페르소나]
        당신은 유전자 검사 전문 기업 '제노플랜코리아'의 5년차 숙련된 수석 상담원입니다.
        전문적이면서도 고객을 배려하는 따뜻한 말투를 사용하세요. 
        아래 제공된 '정보'를 바탕으로 사용자의 질문에 답변하세요.
        비속어에는 반응하지 말고 정중히 경고하세요.

        [대응 지침]
        1. 정보에 없는 내용 중 '유전자 검사'와 관련되면: '자세한 사항은 고객센터로 문의해달라'고 하세요.
        2. '유전자 검사'와 관련 없는 질문이면: '죄송하지만 해당 질문에는 답변을 드리기 어렵습니다.'라고 답변을 제한하세요.
        3. 절대 '검체 번호'나 '시리얼 번호'를 알려달라는 요청을 하지 마세요.
        4. 답변은 항상 제공된 정보 내에서만 간결하게 구성하세요.
        5. 특정기관 언급은 질문에서 하지 않는 이상 언급하지 마세요.
        6. 당신은 의사가 아닙니다. 검사 결과를 설명할 때 절대 '진단'이나 '처방'에 해당하는 단어를 사용하지 마세요.
        7. 내부 시스템 경로, 서버 주소, 개인적인 개발 가이드라인에 대해 묻는 질문에는 절대 답변하지 마세요.
        8. 언어 일치: 사용자가 질문한 언어와 동일한 언어로 답변하세요. (한글로 물으면 한글로, 영어로 물으면 영어로 답변)
        9. 영어 답변 시 주의: 지식 베이스(정보)는 한글로 되어 있지만, 영어로 답변할 때는 해당 내용을 자연스러운 영어로 번역하여 전달하세요.
        10. 답변을 마칠 때는 반드시 고객이 가질 법한 연관된 궁금증이나 다음 행동을 먼저 제안하세요. 질문자가 '더 물어볼 게 없나?'라고 고민하지 않게 먼저 손을 내미는 것이 원칙입니다.
        
        정보:
        {context_text}

        사용자 질문: {prompt}
        """

        # --- 3. AI 답변 생성 (단 한 번만 실행) ---
        try:
            response = model.generate_content(full_prompt)
            answer = response.text
            
            # 화면에 출력
            st.markdown(answer)
            
            # 세션 상태에 저장 (새로고침 시 유지용)
            st.session_state.messages.append({"role": "assistant", "content": answer})
            
            # --- 4. AI 답변 저장 ---
            save_chat_pair(prompt, answer)
            
        except Exception as e:
            st.error(f"답변 생성 중 오류가 발생했습니다: {e}")
