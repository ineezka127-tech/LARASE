# 작업 메모 (Claude용)

- 사용자는 특수교사. 답변은 한국어로.
- **SQL 업데이트 파일을 새로 만들거나 바꾸면, 답변 맨 끝에 그 SQL 전체를 코드 블록으로 붙여 줄 것** (사용자가 GitHub에서 복사하지 않고 채팅에서 바로 복사해 Supabase SQL Editor에 붙여넣음).
- test01(예쁘구나)은 선생님 테스트 계정 → 정답률·통계 분석에서 제외.
- Supabase MCP 연결됨 (project_id: ekuspzoycrtabcxvhpxm). 사용자가 SQL 업데이트를 **직접 적용해도 된다고 허락함** → apply_migration으로 적용하고, 그래도 답변 끝에 SQL 전체를 붙일 것.
- 페이지: index.html = 학생, teacher.html = 선생님 (window.APP_MODE, 로그인 저장 키가 다름).
- 그림: 챗지피티가 그린 원본을 선생님이 `art/raw/<종류>/<그림 id>.png`로 올림 → `python3 tools/art_convert.py` 실행(도트로 변환, `art/manifest.json` 갱신) → 커밋. 안내·그림 id 목록은 `art/README.md`. 그림이 없으면 이모지/기존 그림으로 자동 대체.
- 그림 시각 기준 = 몬스터 v1 (`art/reference/monsters_v1.png`, 특징은 `art/README.md` '시각 기준'). 새 몬스터·펫·진화형은 이 기준에 맞출 것. 진화형 id는 `<id>_2`, `<id>_3`.
- **그림(챗지피티 협업) 작업은 하위 세션 '🎨 그림 작업 (챗지피티 협업)'에서 진행** (사용자 결정). 메인 세션에서 그림 zip을 받으면 그 세션으로 안내. 앱 기능·DB는 메인 세션 담당.
