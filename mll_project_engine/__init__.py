"""
MLL Project Engine -  프로젝트 도메인 관리 패키지

이 패키지는 MLL 시스템의 프로젝트 관련 모든 기능을 독립적으로 제공합니다:
- 프로젝트 생성/조회/수정/삭제 (CRUD)
- 카테고리 관리 (전체 기능)
- 룰 관리 (전체 기능)
- 템플릿 관리
- 분류 프롬프트 생성
- 안전 설정 관리

사용 예시:
    from mll_project_engine import ProjectManager
    
    # ProjectManager 초기화
    pm = ProjectManager(db_path="your_database.sqlite3")
    
    # 사용자 프로젝트 로드
    projects = pm.load_user_projects(user_id=1)
    
    # 특정 프로젝트 조회
    project = pm.get_project("PROJECT_KEY")
    
    # 분류 프롬프트 생성
    prompt = project.get_classification_prompt()
"""

from .config import PACKAGE_NAME, PACKAGE_VERSION, PACKAGE_DESCRIPTION
from .project import Project
from .project_manager import ProjectManager
from .category_manager import CategoryManager
from .rule_manager import RuleManager
from .template_manager import TemplateManager

# 패키지 정보
__name__ = PACKAGE_NAME
__version__ = PACKAGE_VERSION
__description__ = PACKAGE_DESCRIPTION
__author__ = "MLL Team"

# 공개 API
__all__ = [
    'Project',
    'ProjectManager', 
    'CategoryManager',
    'RuleManager',
    'TemplateManager'
]

print(f"🚀 [MLL Project Engine] v{__version__} 로드 완료")
print(f"📦 [API] {', '.join(__all__)} 사용 가능")
