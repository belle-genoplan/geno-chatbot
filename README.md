# geno-chatbot
## 🤝 팀원 협업 및 테스트 가이드 (Branch 기반)

우리 팀 챗봇을 개선하고 각자 독립된 환경에서 테스트하기 위한 가이드입니다.

### 1단계: 나만의 작업 공간(Branch) 만들기
1. 본 저장소(Repository) 상단의 **`main`** 브랜치 버튼을 클릭합니다.
   github 주소 : https://github.com/Aaron-genoplan/geno-chatbot
2. `Find or create a branch...` 칸에 본인 영문 이름(예: `test-aaron`)을 입력합니다.
3. 아래에 나타나는 **[Create branch: test-name from main]**을 클릭하여 브랜치를 생성합니다.

### 2단계: 데이터 수정 및 저장 (GitHub 웹)
1. 현재 브랜치가 본인 이름으로 설정되어 있는지 확인합니다.
2. `app.py` or `knowledge.json` 파일을 클릭한 후, 우측 상단의 **연필 아이콘(Edit this file)**을 누릅니다. 
  (json file은 형식을 맞춰야해서 엑셀파일로 전달해주시면 바꿔서 드릴 수 있습니다.(줄바꿈 금지))
3. 담당한 카테고리의 Q&A 데이터를 추가하거나 수정합니다.
4. 수정을 마쳤다면 하단의 **[Commit changes...]** 버튼을 눌러 저장합니다.

### 3단계: 나만의 테스트용 챗봇 배포 (Streamlit Cloud)
각자의 수정 사항을 실시간 웹에서 확인하려면 별도의 앱 배포가 필요합니다.
1. [Streamlit Community Cloud](https://share.streamlit.io/)에 접속하여 로그인합니다.
2. **[Create app]** 버튼을 누릅니다.
3. 설정값 입력:
   - **Repository**: `[본인 계정]/geno-chatbot`
   - **Branch**: `main`이 아닌 **[본인 이름 브랜치]** 선택 👈 **중요!**
   - **Main file path**: `app.py`
4. **[Advanced settings...]** 클릭 후 **Secrets** 탭에 아래 내용 입력:
   ```toml
   GOOGLE_API_KEY = "전달받은_실제_API_키"

5. [Deploy!]를 누르면 본인 전용 챗봇 주소가 생성됩니다.
