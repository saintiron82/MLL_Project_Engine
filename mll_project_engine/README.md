# MLL Project Engine

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://python.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-0.1.0-orange.svg)](package.json)

**완전한 MLL 프로젝트 도메인 관리 패키지** - 다중 LLM 오케스트레이션을 위한 독립 라이브러리

## 🎯 개요

MLL Project Engine은 다중 LLM 기반 오케스트레이션 시스템의 핵심 프로젝트 도메인을 관리하는 독립 패키지입니다. 

### 핵심 특징
- 🏗️ **완전한 Manager 패턴**: CategoryManager, RuleManager, TemplateManager로 도메인 분리
- 🎨 **프레임워크 독립적**: Flask, Django, FastAPI 등 어디서든 사용 가능
- 💾 **캐시 최적화**: 메모리 캐시와 지능형 무효화로 성능 최적화
- 🔒 **안전 설정**: Gemini AI 안전 설정 완전 지원
- 📝 **동적 프롬프트**: 프로젝트별 카테고리/룰 기반 프롬프트 자동 생성

## 🚀 설치

### Git에서 직접 설치
```bash
pip install git+https://github.com/saintiron82/MLL_Project_Engine.git
```

### 로컬 개발용
```bash
git clone https://github.com/saintiron82/MLL_Project_Engine.git
cd MLL_Project_Engine
pip install -e .
```

## 📖 사용법

### 기본 사용
```python
from mll_project_engine import ProjectManager, CategoryManager, RuleManager, TemplateManager

# 데이터베이스 연결
pm = ProjectManager(db_path="your_database.sqlite3")

# 사용자 프로젝트 로드
projects = pm.load_user_projects(user_id=1)
print(f"로드된 프로젝트: {len(projects)}개")

# 특정 프로젝트 조회
project = pm.get_project("PROJECT_KEY")
if project:
    print(f"프로젝트: {project.name}")
    print(f"설명: {project.description}")
```

### 프로젝트 생성
```python
# 새 프로젝트 생성
new_project = pm.create_project(
    name="AI 여성친화 대화봇",
    description="여성과의 대화에 특화된 AI 어시스턴트",
    project_type="personal",
    user_id=1,
    template_id=1
)

if new_project:
    print(f"✅ 프로젝트 생성: {new_project.project_key}")
```

### 카테고리 관리
```python
# CategoryManager 독립 사용
cm = CategoryManager(db_path="your_database.sqlite3")

# 글로벌 카테고리 조회
global_categories = cm.get_global_categories()
if global_categories['success']:
    for category in global_categories['data']:
        print(f"카테고리: {category['name']}")

# 새 카테고리 생성
new_category = cm.create_category(
    name="여성과의 대화",
    description="여성과의 대화를 향상시키는 카테고리",
    relevant_info_types=["나이", "취향", "관심사"],
    mandatory_info_types=["이름"],
    scope="global"
)
```

### 룰 관리
```python
# RuleManager 독립 사용
rm = RuleManager(db_path="your_database.sqlite3")

# 글로벌 룰 조회
global_rules = rm.get_global_rules()
if global_rules['success']:
    for rule in global_rules['rules']:
        print(f"룰: {rule['rule_name']}")

# 새 룰 생성
new_rule = rm.create_rule({
    'rule_name': 'korean_preference',
    'rule_scope': 'global',
    'rule_type': 'response',
    'rule_content': '한국어로 친근하게 대화해주세요',
    'description': '한국어 선호 설정'
})
```

### 동적 프롬프트 생성
```python
# 프로젝트별 분류 프롬프트 자동 생성
project = pm.get_project("PROJECT_KEY")
if project:
    # 카테고리/룰/템플릿 기반 프롬프트 자동 생성
    classification_prompt = project.get_classification_prompt()
    print("=== 동적 생성된 분류 프롬프트 ===")
    print(classification_prompt)
    
    # 템플릿 정보 요약
    template_info = project.get_template_info()
    print(f"카테고리: {template_info['categories_count']}개")
    print(f"룰: {template_info['rules_count']}개")
    print(f"템플릿: {'있음' if template_info['has_template'] else '없음'}")
```

### 안전 설정
```python
# 프로젝트 안전 설정 업데이트
success = pm.update_project("PROJECT_KEY", 
    safety_harassment='BLOCK_MEDIUM_AND_ABOVE',
    safety_hate_speech='BLOCK_MEDIUM_AND_ABOVE',
    safety_sexually_explicit='BLOCK_MEDIUM_AND_ABOVE',
    safety_dangerous_content='BLOCK_MEDIUM_AND_ABOVE'
)

if success:
    print("✅ 안전 설정 업데이트 완료")
```

## 🏗️ 아키텍처

### Manager 패턴
```
mll_project_engine/
├── ProjectManager     # 프로젝트 도메인 오케스트레이션
├── CategoryManager    # 카테고리 도메인 관리
├── RuleManager       # 룰 도메인 관리
├── TemplateManager   # 템플릿 도메인 관리
└── Project          # 프로젝트 엔티티
```

### 의존성 주입
```python
# Project 엔티티는 모든 Manager를 주입받아 사용
project = Project(project_data, db_path)
# project.category_manager -> CategoryManager
# project.rule_manager -> RuleManager  
# project.template_manager -> TemplateManager
```

### 캐시 시스템
```python
# 지능형 캐시 무효화
project.invalidate_cache()  # 모든 캐시 무효화
pm.clear_cache()           # ProjectManager 캐시 무효화
```

## 📊 지원 기능

### 프로젝트 관리
- ✅ 프로젝트 CRUD (생성/조회/수정/삭제)
- ✅ 사용자별 프로젝트 로드
- ✅ 프로젝트 통계 및 상태 관리
- ✅ 메모리 캐시 최적화

### 카테고리 관리
- ✅ 글로벌/프로젝트별 카테고리
- ✅ relevant_info_types/mandatory_info_types 지원
- ✅ 카테고리 CRUD 완전 지원
- ✅ 프로젝트 적용 관리

### 룰 관리
- ✅ 글로벌/프로젝트별 룰
- ✅ 룰 우선순위 및 적용 단계
- ✅ 룰 CRUD 완전 지원
- ✅ 프로젝트 적용 관리

### 템플릿 관리
- ✅ 템플릿 CRUD 완전 지원
- ✅ 프로젝트별 템플릿 연결
- ✅ 동적 프롬프트 치환 ({{categories}}, {{rules}})

### 안전 설정
- ✅ Gemini AI 안전 설정 완전 지원
- ✅ 4가지 안전 카테고리 (harassment, hate_speech, sexually_explicit, dangerous_content)
- ✅ 설정별 차등 적용

## 🔧 데이터베이스 스키마

### 지원 테이블
- `project` - 프로젝트 기본 정보
- `categories` - 카테고리 정보
- `rules` - 룰 정보  
- `project_template` - 템플릿 정보
- `user` - 사용자 정보 (연결용)

### 필수 컬럼
```sql
-- project 테이블 핵심 컬럼
project_key TEXT PRIMARY KEY
name TEXT NOT NULL
description TEXT
category_ids TEXT  -- JSON 배열
rule_ids TEXT      -- JSON 배열  
template_id INTEGER
safety_* TEXT      -- 안전 설정들

-- categories 테이블
id INTEGER PRIMARY KEY
name TEXT NOT NULL
relevant_info_types TEXT  -- JSON 배열
mandatory_info_types TEXT -- JSON 배열
scope TEXT               -- 'global' or 'project'
project_key TEXT         -- 프로젝트별 카테고리용

-- rules 테이블  
rule_id INTEGER PRIMARY KEY
rule_name TEXT NOT NULL
rule_content TEXT
rule_scope TEXT          -- 'global' or 'project'
project_key TEXT         -- 프로젝트별 룰용
priority_order INTEGER

-- project_template 테이블
id INTEGER PRIMARY KEY
name TEXT NOT NULL
content TEXT             -- 템플릿 내용 ({{categories}}, {{rules}} 치환 지원)
```

## 🚀 성능 최적화

### 메모리 캐시
- 프로젝트별 카테고리/룰/템플릿 캐시
- 사용자별 프로젝트 목록 캐시
- 지능형 캐시 무효화

### 데이터베이스 최적화
- 연결 풀링 지원
- 트랜잭션 최적화
- 인덱스 활용 권장

## 📈 로깅 시스템

패키지는 이모지 기반 로깅을 제공합니다:
- ✅ 성공 작업
- ❌ 오류 발생
- ⚠️ 경고 상황
- 🔄 캐시 작업
- 🏗️ 초기화 작업

## 🔗 통합 예시

### Flask 웹앱에서 사용
```python
from flask import Flask, jsonify
from mll_project_engine import ProjectManager

app = Flask(__name__)
pm = ProjectManager(db_path="app_database.sqlite3")

@app.route('/api/projects/<user_id>')
def get_user_projects(user_id):
    projects = pm.load_user_projects(int(user_id))
    return jsonify([p.to_dict() for p in projects.values()])

@app.route('/api/projects/<project_key>/prompt')  
def get_classification_prompt(project_key):
    project = pm.get_project(project_key)
    if project:
        return {'prompt': project.get_classification_prompt()}
    return {'error': 'Project not found'}, 404
```

### Django에서 사용
```python
from django.http import JsonResponse
from mll_project_engine import ProjectManager

pm = ProjectManager(db_path=settings.MLL_DB_PATH)

def project_prompt(request, project_key):
    project = pm.get_project(project_key)
    if project:
        return JsonResponse({
            'prompt': project.get_classification_prompt(),
            'categories': project.get_template_info()['categories_count'],
            'rules': project.get_template_info()['rules_count']
        })
    return JsonResponse({'error': 'Not found'}, status=404)
```

## 🛠️ 개발

### 요구사항
- Python 3.8+
- SQLite3
- JSON 지원

### 의존성
```txt
# 최소 의존성 (표준 라이브러리만 사용)
sqlite3  # 표준 라이브러리
json     # 표준 라이브러리  
os       # 표준 라이브러리
datetime # 표준 라이브러리
```

### 테스트
```bash
# 패키지 테스트 
python test_complete_manager_pattern.py

# 독립 패키지 테스트
python test_independent_package.py
```

## 📝 라이센스

MIT License - 자세한 내용은 [LICENSE](LICENSE) 파일을 참조하세요.

## 🤝 기여

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📞 지원

이슈나 질문이 있으시면 [GitHub Issues](https://github.com/saintiron82/MLL_Project_Engine/issues)에 등록해주세요.

---

**MLL Project Engine** - 다중 LLM 오케스트레이션의 핵심 💎
