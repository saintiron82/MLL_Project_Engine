"""
MLL Project Engine - 설정 파일
독립 패키지 설정
"""
import os

# 패키지 정보
PACKAGE_NAME = "mll-project-engine"
PACKAGE_VERSION = "0.1.0"
PACKAGE_DESCRIPTION = "완전한 MLL 프로젝트 도메인 관리 패키지"

# 기본 데이터베이스 경로
DEFAULT_DB_PATH = os.path.join('DB', 'mydb.sqlite3')

# 안전 설정 기본값
DEFAULT_SAFETY_SETTINGS = {
    'harassment': 'BLOCK_MEDIUM_AND_ABOVE',
    'hate_speech': 'BLOCK_MEDIUM_AND_ABOVE', 
    'sexually_explicit': 'BLOCK_MEDIUM_AND_ABOVE',
    'dangerous_content': 'BLOCK_MEDIUM_AND_ABOVE'
}

# 프로젝트 기본 설정
DEFAULT_PROJECT_TYPE = 'personal'
DEFAULT_PROJECT_STATUS = 'active'

# 캐시 설정
CACHE_TTL = 600  # 10분 (초단위)
MAX_CACHE_SIZE = 100  # 최대 캐시 항목 수

# 로깅 설정
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'

print(f"📦 [Config] {PACKAGE_NAME} v{PACKAGE_VERSION} 설정 로드 완료")
