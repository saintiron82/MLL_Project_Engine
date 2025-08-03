"""
프로젝트 매니저 - MLL Project Engine 독립 패키지
완전한 프로젝트 도메인 관리 (Project + Category + Rule + Template)
"""
import sqlite3
import os
from datetime import datetime
from typing import Dict, List, Optional
import uuid

from .project import Project
from .category_manager import CategoryManager
from .rule_manager import RuleManager
from .template_manager import TemplateManager


class ProjectManager:
    """완전한 프로젝트 도메인 관리 - 독립 패키지 버전"""
    
    def __init__(self, db_path: str = None):
        """
        ProjectManager 초기화
        
        Args:
            db_path: 데이터베이스 경로 (독립 패키지용)
        """
        self.db_path = db_path or os.path.join('DB', 'mydb.sqlite3')
        
        # 메모리 캐시
        self._loaded_projects: Dict[str, Project] = {}  # 로드된 프로젝트들 
        self._user_projects_cache: Dict[int, List[dict]] = {}  # 사용자별 프로젝트 캐시
        
        # 도메인 매니저들 초기화
        self.category_manager = CategoryManager(self.db_path)
        self.rule_manager = RuleManager(self.db_path)
        self.template_manager = TemplateManager(self.db_path)
        
        print(f"✅ [ProjectManager] 독립 패키지 초기화 완료 (DB: {self.db_path})")
        
    def get_db_connection(self):
        """데이터베이스 연결"""
        return sqlite3.connect(self.db_path)
    
    def load_project_into_memory(self, project_key: str) -> Optional[Project]:
        """프로젝트를 메모리에 로드 - Project 인스턴스 반환"""
        if project_key in self._loaded_projects:
            return self._loaded_projects[project_key]
        
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # 프로젝트 기본 정보 조회
            cursor.execute("""
                SELECT p.*, u.user_name as owner_name
                FROM project p
                LEFT JOIN user u ON p.created_by_user_id = u.user_id
                WHERE p.project_key = ?
            """, (project_key,))
            
            project_data = cursor.fetchone()
            conn.close()
            
            if not project_data:
                print(f"❌ [ProjectManager] 프로젝트를 찾을 수 없습니다: {project_key}")
                return None
            
            # 딕셔너리로 변환
            columns = [
                'project_key', 'name', 'description', 'rule_ids', 'created_at', 'updated_at',
                'type', 'created_by_user_id', 'template_id', 'status', 'is_approved',
                'safety_harassment', 'safety_hate_speech', 'safety_sexually_explicit', 
                'safety_dangerous_content', 'owner_name'
            ]
            
            project_dict = {}
            for i, column in enumerate(columns):
                if i < len(project_data):
                    project_dict[column] = project_data[i]
            
            # Project 인스턴스 생성
            project = Project(project_dict, self.db_path)
            
            # 메모리에 캐시
            self._loaded_projects[project_key] = project
            
            print(f"✅ [ProjectManager] 프로젝트 로드 완료: {project_key}")
            return project
            
        except Exception as e:
            print(f"❌ [ProjectManager] 프로젝트 로드 실패: {e}")
            return None
    
    def get_project(self, project_key: str) -> Optional[Project]:
        """프로젝트 조회 (메모리 우선)"""
        return self.load_project_into_memory(project_key)
    
    def load_user_projects(self, user_id: int, force_reload: bool = False) -> Dict[str, Project]:
        """사용자의 프로젝트들을 로드 (Project 인스턴스 딕셔너리 반환)"""
        if not force_reload and user_id in self._user_projects_cache:
            # 캐시된 데이터를 Project 인스턴스로 변환
            cached_projects = {}
            for project_data in self._user_projects_cache[user_id]:
                project_key = project_data['project_key']
                if project_key not in self._loaded_projects:
                    self._loaded_projects[project_key] = Project(project_data, self.db_path)
                cached_projects[project_key] = self._loaded_projects[project_key]
            return cached_projects
        
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # 사용자의 프로젝트들 조회 (생성자 + 참여자)
            cursor.execute("""
                SELECT DISTINCT p.*, u.user_name as owner_name,
                       CASE 
                           WHEN p.created_by_user_id = ? THEN 'owner'
                           ELSE 'participant'
                       END as role
                FROM project p
                LEFT JOIN user u ON p.created_by_user_id = u.user_id
                LEFT JOIN project_members pm ON p.project_key = pm.project_key
                WHERE p.created_by_user_id = ? OR pm.user_id = ?
                ORDER BY p.updated_at DESC
            """, (user_id, user_id, user_id))
            
            project_rows = cursor.fetchall()
            conn.close()
            
            # 컬럼 이름 매핑
            columns = [
                'project_key', 'name', 'description', 'rule_ids', 'created_at', 'updated_at',
                'type', 'created_by_user_id', 'template_id', 'status', 'is_approved',
                'safety_harassment', 'safety_hate_speech', 'safety_sexually_explicit', 
                'safety_dangerous_content', 'owner_name', 'role'
            ]
            
            projects = {}
            project_data_list = []
            
            for row in project_rows:
                project_dict = {}
                for i, column in enumerate(columns):
                    if i < len(row):
                        project_dict[column] = row[i]
                
                project_key = project_dict['project_key']
                
                # Project 인스턴스 생성
                project = Project(project_dict, self.db_path)
                projects[project_key] = project
                
                # 메모리에 캐시
                self._loaded_projects[project_key] = project
                
                # 사용자 캐시용 데이터 저장
                project_data_list.append(project_dict)
            
            # 사용자별 캐시 업데이트
            self._user_projects_cache[user_id] = project_data_list
            
            print(f"✅ [ProjectManager] 사용자 {user_id}의 프로젝트 {len(projects)}개 로드")
            return projects
            
        except Exception as e:
            print(f"❌ [ProjectManager] 사용자 프로젝트 로드 실패: {e}")
            return {}
    
    def create_project(self, name: str, description: str = '', 
                      project_type: str = 'personal', user_id: int = None,
                      template_id: str = None, **kwargs) -> Optional[Project]:
        """새 프로젝트 생성"""
        try:
            # 프로젝트 키 생성
            project_key = str(uuid.uuid4()).replace('-', '').upper()[:8]
            
            # 기본값 설정
            now = datetime.now().isoformat()
            
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # 프로젝트 생성
            cursor.execute("""
                INSERT INTO project 
                (project_key, name, description, type, created_by_user_id, 
                 template_id, status, is_approved, created_at, updated_at,
                 safety_harassment, safety_hate_speech, safety_sexually_explicit, safety_dangerous_content)
                VALUES (?, ?, ?, ?, ?, ?, 'active', 1, ?, ?, 
                        'BLOCK_MEDIUM_AND_ABOVE', 'BLOCK_MEDIUM_AND_ABOVE', 
                        'BLOCK_MEDIUM_AND_ABOVE', 'BLOCK_MEDIUM_AND_ABOVE')
            """, (project_key, name, description, project_type, user_id, 
                  template_id, now, now))
            
            conn.commit()
            conn.close()
            
            # 생성된 프로젝트 로드
            project = self.load_project_into_memory(project_key)
            
            # 캐시 무효화
            if user_id in self._user_projects_cache:
                del self._user_projects_cache[user_id]
            
            print(f"✅ [ProjectManager] 프로젝트 생성 완료: {project_key}")
            return project
            
        except Exception as e:
            print(f"❌ [ProjectManager] 프로젝트 생성 실패: {e}")
            return None
    
    def get_templates(self) -> List[Dict]:
        """템플릿 목록 조회 - TemplateManager 활용"""
        try:
            result = self.template_manager.get_all_templates(include_inactive=False)
            
            if result.get('success') and result.get('data'):
                return result['data']
            else:
                print(f"⚠️ [ProjectManager] TemplateManager에서 템플릿 조회 실패: {result.get('message', 'Unknown error')}")
                return []
            
        except Exception as e:
            print(f"❌ [ProjectManager] TemplateManager를 통한 템플릿 조회 실패: {e}")
            return []
    
    def get_project_template_info(self, project_key: str) -> Optional[Dict]:
        """프로젝트의 템플릿 정보 조회 - TemplateManager 활용"""
        try:
            result = self.template_manager.get_project_template(project_key)
            
            if result.get('success') and result.get('data'):
                return result['data']
            else:
                print(f"⚠️ [ProjectManager] TemplateManager에서 프로젝트 템플릿 조회 실패: {result.get('message', 'Unknown error')}")
                return None
            
        except Exception as e:
            print(f"❌ [ProjectManager] TemplateManager를 통한 프로젝트 템플릿 조회 실패: {e}")
            return None
    
    def update_project(self, project_key: str, **kwargs) -> bool:
        """프로젝트 정보 업데이트"""
        try:
            # 허용된 필드만 업데이트
            allowed_fields = [
                'name', 'description', 'type', 'template_id', 'status',
                'safety_harassment', 'safety_hate_speech', 
                'safety_sexually_explicit', 'safety_dangerous_content'
            ]
            
            update_fields = []
            params = []
            
            for field, value in kwargs.items():
                if field in allowed_fields:
                    update_fields.append(f"{field} = ?")
                    params.append(value)
            
            if not update_fields:
                print("⚠️ [ProjectManager] 업데이트할 필드가 없습니다")
                return False
            
            # updated_at 추가
            update_fields.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(project_key)
            
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            query = f"UPDATE project SET {', '.join(update_fields)} WHERE project_key = ?"
            cursor.execute(query, params)
            
            conn.commit()
            conn.close()
            
            # 메모리 캐시 무효화
            if project_key in self._loaded_projects:
                project = self._loaded_projects[project_key]
                project.update_project_info(**kwargs)
            
            print(f"✅ [ProjectManager] 프로젝트 업데이트 완료: {project_key}")
            return True
            
        except Exception as e:
            print(f"❌ [ProjectManager] 프로젝트 업데이트 실패: {e}")
            return False
    
    def delete_project(self, project_key: str) -> bool:
        """프로젝트 삭제"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # 관련 데이터도 함께 삭제
            cursor.execute("DELETE FROM project_members WHERE project_key = ?", (project_key,))
            cursor.execute("DELETE FROM categories WHERE project_key = ?", (project_key,))
            cursor.execute("DELETE FROM rules WHERE project_key = ?", (project_key,))
            cursor.execute("DELETE FROM project WHERE project_key = ?", (project_key,))
            
            conn.commit()
            conn.close()
            
            # 메모리 캐시에서 제거
            if project_key in self._loaded_projects:
                del self._loaded_projects[project_key]
            
            # 사용자 캐시 무효화
            self._user_projects_cache.clear()
            
            print(f"✅ [ProjectManager] 프로젝트 삭제 완료: {project_key}")
            return True
            
        except Exception as e:
            print(f"❌ [ProjectManager] 프로젝트 삭제 실패: {e}")
            return False
    
    def clear_cache(self):
        """모든 캐시 초기화"""
        self._loaded_projects.clear()
        self._user_projects_cache.clear()
        print("🔄 [ProjectManager] 캐시 초기화 완료")
    
    def get_project_statistics(self) -> Dict:
        """프로젝트 통계 정보"""
        try:
            conn = self.get_db_connection()
            cursor = conn.cursor()
            
            # 총 프로젝트 수
            cursor.execute("SELECT COUNT(*) FROM project")
            total_projects = cursor.fetchone()[0]
            
            # 활성 프로젝트 수
            cursor.execute("SELECT COUNT(*) FROM project WHERE status = 'active'")
            active_projects = cursor.fetchone()[0]
            
            # 프로젝트 타입별 통계
            cursor.execute("SELECT type, COUNT(*) FROM project GROUP BY type")
            type_stats = dict(cursor.fetchall())
            
            conn.close()
            
            return {
                'total_projects': total_projects,
                'active_projects': active_projects,
                'type_statistics': type_stats,
                'cached_projects': len(self._loaded_projects)
            }
            
        except Exception as e:
            print(f"❌ [ProjectManager] 통계 조회 실패: {e}")
            return {}
    
    def __str__(self):
        return f"ProjectManager(cached_projects={len(self._loaded_projects)}, db={self.db_path})"
