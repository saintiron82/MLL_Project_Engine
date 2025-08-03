"""
카테고리 관리 매니저 - 글로벌 및 프로젝트별 카테고리 관리
"""
import sqlite3
import os
import json
from datetime import datetime
from typing import List, Dict, Optional, Any


class CategoryManager:
    """카테고리 관리 클래스"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or os.path.join('DB', 'mydb.sqlite3')
        self._memory_cache = {}  # 카테고리 메모리 캐시
        
    def _get_db_connection(self):
        """DB 연결 반환"""
        return sqlite3.connect(self.db_path)
        
    def _execute_query(self, query: str, params: tuple = (), fetch: str = None):
        """쿼리 실행 헬퍼"""
        try:
            conn = self._get_db_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            if fetch == 'one':
                result = cursor.fetchone()
            elif fetch == 'all':
                result = cursor.fetchall()
            else:
                result = cursor.rowcount
                
            conn.commit()
            conn.close()
            return result
        except Exception as e:
            print(f"❌ [CategoryManager] DB 쿼리 실패: {e}")
            return None

    def create_category(self, name: str, description: str = '', 
                       relevant_info_types: List[str] = None, 
                       mandatory_info_types: List[str] = None, 
                       scope: str = 'global', 
                       project_key: str = None) -> Optional[Dict[str, Any]]:
        """새 카테고리 생성"""
        try:
            # 입력 검증
            if not name or not name.strip():
                print("❌ [CategoryManager] 카테고리 이름이 필요합니다")
                return None
                
            # scope 검증
            if scope not in ['global', 'project']:
                print("❌ [CategoryManager] scope는 'global' 또는 'project'만 가능합니다")
                return None
                
            # project scope인 경우 project_key 필수
            if scope == 'project' and not project_key:
                print("❌ [CategoryManager] 프로젝트 범위 카테고리는 project_key가 필요합니다")
                return None
                
            # 중복 이름 검사 (같은 scope/project 내에서)
            existing = self.get_category_by_name(name, scope, project_key)
            if existing:
                print(f"❌ [CategoryManager] 이미 존재하는 카테고리 이름입니다: {name}")
                return None
            
            # JSON 변환
            relevant_info_json = json.dumps(relevant_info_types or [], ensure_ascii=False)
            mandatory_info_json = json.dumps(mandatory_info_types or [], ensure_ascii=False)
            
            # DB에 삽입
            query = """
                INSERT INTO categories 
                (name, description, relevant_info_types, mandatory_info_types, scope, project_key, is_active)
                VALUES (?, ?, ?, ?, ?, ?, 1)
            """
            params = (name.strip(), description.strip(), relevant_info_json, 
                     mandatory_info_json, scope, project_key)
            
            conn = self._get_db_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            category_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            if category_id:
                # 생성된 카테고리 정보 반환
                category_data = {
                    'id': category_id,
                    'name': name.strip(),
                    'description': description.strip(),
                    'relevant_info_types': relevant_info_types or [],
                    'mandatory_info_types': mandatory_info_types or [],
                    'scope': scope,
                    'project_key': project_key
                }
                
                # 메모리 캐시 업데이트
                cache_key = f"{scope}_{project_key or 'global'}"
                if cache_key in self._memory_cache:
                    self._memory_cache[cache_key].append(category_data)
                
                print(f"✅ [CategoryManager] 카테고리 생성 완료: {name} (ID: {category_id})")
                return category_data
            else:
                print("❌ [CategoryManager] 카테고리 생성 실패")
                return None
                
        except Exception as e:
            print(f"❌ [CategoryManager] 카테고리 생성 중 오류: {e}")
            return None

    def get_category_by_id(self, category_id: int) -> Optional[Dict[str, Any]]:
        """ID로 카테고리 조회"""
        try:
            query = "SELECT * FROM categories WHERE id = ?"
            result = self._execute_query(query, (category_id,), fetch='one')
            
            if result:
                return self._format_category_data(result)
            return None
            
        except Exception as e:
            print(f"❌ [CategoryManager] 카테고리 조회 실패 (ID: {category_id}): {e}")
            return None

    def get_category_by_name(self, name: str, scope: str = 'global', 
                           project_key: str = None) -> Optional[Dict[str, Any]]:
        """이름으로 카테고리 조회 (중복 검사용)"""
        try:
            if scope == 'global':
                query = "SELECT * FROM categories WHERE name = ? AND scope = 'global'"
                params = (name,)
            else:
                query = "SELECT * FROM categories WHERE name = ? AND scope = 'project' AND project_key = ?"
                params = (name, project_key)
                
            result = self._execute_query(query, params, fetch='one')
            
            if result:
                return self._format_category_data(result)
            return None
            
        except Exception as e:
            print(f"❌ [CategoryManager] 카테고리 이름 조회 실패: {e}")
            return None

    def get_categories(self, scope: str = None, project_key: str = None) -> List[Dict[str, Any]]:
        """카테고리 목록 조회"""
        try:
            # 캐시 키 생성
            cache_key = f"{scope or 'all'}_{project_key or 'global'}"
            
            # 메모리 캐시 확인
            if cache_key in self._memory_cache:
                print(f"📋 [CategoryManager] 캐시에서 카테고리 조회: {len(self._memory_cache[cache_key])}개")
                return self._memory_cache[cache_key]
            
            # DB에서 조회
            if scope is None:
                # 모든 카테고리 조회
                query = "SELECT * FROM categories ORDER BY scope, name"
                params = ()
            elif scope == 'global':
                # 글로벌 카테고리만 조회
                query = "SELECT * FROM categories WHERE scope = 'global' ORDER BY name"
                params = ()
            elif scope == 'project' and project_key:
                # 특정 프로젝트의 카테고리 + 글로벌 카테고리
                query = """
                    SELECT * FROM categories 
                    WHERE (scope = 'global') OR (scope = 'project' AND project_key = ?)
                    ORDER BY scope, name
                """
                params = (project_key,)
            else:
                return []
                
            results = self._execute_query(query, params, fetch='all')
            
            if results:
                categories = [self._format_category_data(row) for row in results]
                # 메모리 캐시 저장
                self._memory_cache[cache_key] = categories
                print(f"📋 [CategoryManager] 카테고리 목록 조회 완료: {len(categories)}개")
                return categories
            
            return []
            
        except Exception as e:
            print(f"❌ [CategoryManager] 카테고리 목록 조회 실패: {e}")
            return []

    def update_category(self, category_id: int, **updates) -> bool:
        """카테고리 정보 수정"""
        try:
            # 기존 카테고리 확인
            existing = self.get_category_by_id(category_id)
            if not existing:
                print(f"❌ [CategoryManager] 카테고리를 찾을 수 없습니다 (ID: {category_id})")
                return False
            
            # 업데이트할 필드 준비
            allowed_fields = ['name', 'description', 'relevant_info_types', 'mandatory_info_types']
            update_fields = []
            update_values = []
            
            for field, value in updates.items():
                if field in allowed_fields:
                    if field in ['relevant_info_types', 'mandatory_info_types']:
                        # 리스트를 JSON으로 변환
                        value = json.dumps(value if isinstance(value, list) else [], ensure_ascii=False)
                    update_fields.append(f"{field} = ?")
                    update_values.append(value)
            
            if not update_fields:
                print("❌ [CategoryManager] 업데이트할 필드가 없습니다")
                return False
            
            # 이름 중복 검사 (이름 변경 시)
            if 'name' in updates:
                duplicate = self.get_category_by_name(
                    updates['name'], 
                    existing['scope'], 
                    existing['project_key']
                )
                if duplicate and duplicate['id'] != category_id:
                    print(f"❌ [CategoryManager] 중복된 카테고리 이름입니다: {updates['name']}")
                    return False
            
            # DB 업데이트
            query = f"UPDATE categories SET {', '.join(update_fields)} WHERE id = ?"
            update_values.append(category_id)
            
            result = self._execute_query(query, tuple(update_values))
            
            if result and result > 0:
                # 메모리 캐시 무효화
                self._clear_cache()
                print(f"✅ [CategoryManager] 카테고리 수정 완료 (ID: {category_id})")
                return True
            else:
                print(f"❌ [CategoryManager] 카테고리 수정 실패 (ID: {category_id})")
                return False
                
        except Exception as e:
            print(f"❌ [CategoryManager] 카테고리 수정 중 오류: {e}")
            return False

    def delete_category(self, category_id: int) -> bool:
        """카테고리 삭제"""
        try:
            # 기존 카테고리 확인
            existing = self.get_category_by_id(category_id)
            if not existing:
                print(f"❌ [CategoryManager] 카테고리를 찾을 수 없습니다 (ID: {category_id})")
                return False
            
            # TODO: 카테고리가 사용 중인지 확인 (프로젝트에서 사용 중인 경우 삭제 방지)
            # 현재는 단순 삭제, 추후 참조 확인 로직 추가 필요
            
            query = "DELETE FROM categories WHERE id = ?"
            result = self._execute_query(query, (category_id,))
            
            if result and result > 0:
                # 메모리 캐시 무효화
                self._clear_cache()
                print(f"✅ [CategoryManager] 카테고리 삭제 완료: {existing['name']} (ID: {category_id})")
                return True
            else:
                print(f"❌ [CategoryManager] 카테고리 삭제 실패 (ID: {category_id})")
                return False
                
        except Exception as e:
            print(f"❌ [CategoryManager] 카테고리 삭제 중 오류: {e}")
            return False

    def _format_category_data(self, row: tuple, pure_content_only: bool = False) -> Dict[str, Any]:
        """DB 행을 카테고리 딕셔너리로 변환"""
        try:
            # 컬럼 순서: id, name, description, relevant_info_types, mandatory_info_types, scope, project_key, is_active
            
            if pure_content_only:
                # LLM/프롬프트용 순수 카테고리 내용만 반환
                return {
                    'name': row[1],
                    'description': row[2] or '',
                    'relevant_info_types': json.loads(row[3] or '[]'),
                    'mandatory_info_types': json.loads(row[4] or '[]')
                }
            else:
                # 전체 메타데이터 포함 반환 (관리용)
                return {
                    'id': row[0],
                    'name': row[1],
                    'description': row[2] or '',
                    'relevant_info_types': json.loads(row[3] or '[]'),
                    'mandatory_info_types': json.loads(row[4] or '[]'),
                    'scope': row[5],
                    'project_key': row[6],
                    'is_active': row[7] if len(row) > 7 else 1
                }
        except Exception as e:
            print(f"❌ [CategoryManager] 데이터 포맷 변환 실패: {e}")
            print(f"❌ [CategoryManager] Row 데이터: {row}")
            return {}

    def _clear_cache(self):
        """메모리 캐시 초기화"""
        self._memory_cache.clear()
        print("🗑️ [CategoryManager] 메모리 캐시 초기화")

    def get_project_available_categories(self, project_key: str) -> List[Dict[str, Any]]:
        """프로젝트에서 사용 가능한 카테고리 목록 (글로벌 + 프로젝트 전용)"""
        return self.get_categories(scope='project', project_key=project_key)

    def get_applied_categories_for_project(self, project_key: str, pure_content_only: bool = False) -> List[Dict[str, Any]]:
        """프로젝트에 적용된 카테고리 목록 조회"""
        try:
            # 프로젝트의 category_ids 조회
            query = "SELECT category_ids FROM project WHERE project_key = ?"
            result = self._execute_query(query, (project_key,), fetch='one')

            if not result or not result[0]:
                # no applied categories
                return []

            # JSON 파싱
            try:
                category_ids = json.loads(result[0])
                if not isinstance(category_ids, list):
                    category_ids = []
            except (json.JSONDecodeError, TypeError):
                category_ids = []

            if not category_ids:
                return []

            # 카테고리 상세 정보 조회
            placeholders = ','.join(['?' for _ in category_ids])
            query = f"""
                SELECT id, name, description, relevant_info_types, mandatory_info_types, scope, project_key
                FROM categories 
                WHERE id IN ({placeholders})
                ORDER BY name
            """

            rows = self._execute_query(query, tuple(category_ids), fetch='all')

            if not rows:
                return []

            categories = [self._format_category_data(row, pure_content_only=pure_content_only) for row in rows if row]

            # return category list with format based on pure_content_only parameter
            return categories

        except Exception as e:
            print(f"❌ [CategoryManager] 적용된 카테고리 조회 중 오류: {e}")
            # on error, return empty list
            return []

    def update_project_categories(self, project_key: str, category_ids: List[int]) -> Dict[str, Any]:
        """프로젝트에 적용할 카테고리 목록 업데이트"""
        try:
            # 입력 검증
            if not isinstance(category_ids, list):
                return {
                    'success': False,
                    'message': '카테고리 ID는 배열이어야 합니다.'
                }
            
            # 카테고리 ID 유효성 검증
            if category_ids:
                placeholders = ','.join(['?' for _ in category_ids])
                query = f"SELECT COUNT(*) FROM categories WHERE id IN ({placeholders})"
                result = self._execute_query(query, tuple(category_ids), fetch='one')
                
                if not result or result[0] != len(category_ids):
                    return {
                        'success': False,
                        'message': '일부 카테고리를 찾을 수 없습니다.'
                    }
            
            # JSON 문자열로 변환
            category_ids_json = json.dumps(category_ids) if category_ids else None
            
            # 프로젝트 업데이트
            query = "UPDATE project SET category_ids = ?, updated_at = ? WHERE project_key = ?"
            updated_at = datetime.now().timestamp()
            
            result = self._execute_query(query, (category_ids_json, updated_at, project_key))
            
            if result and result > 0:
                print(f"✅ [CategoryManager] 프로젝트 카테고리 업데이트 완료: {project_key} -> {category_ids}")
                return {
                    'success': True,
                    'message': f'프로젝트에 카테고리 {len(category_ids)}개가 적용되었습니다.'
                }
            else:
                return {
                    'success': False,
                    'message': '프로젝트를 찾을 수 없거나 업데이트에 실패했습니다.'
                }
                
        except Exception as e:
            print(f"❌ [CategoryManager] 프로젝트 카테고리 업데이트 중 오류: {e}")
            return {
                'success': False,
                'message': f'프로젝트 카테고리 업데이트 중 오류: {str(e)}'
            }

    def get_categories_by_project(self, project_key: str) -> Dict[str, Any]:
        """프로젝트별 사용 가능한 카테고리 목록 조회 (글로벌 + 프로젝트 전용)"""
        try:
            # 글로벌 카테고리와 해당 프로젝트 전용 카테고리 조회
            query = """
                SELECT id, name, description, relevant_info_types, mandatory_info_types, scope, project_key
                FROM categories 
                WHERE (scope = 'global' OR (scope = 'project' AND project_key = ?))
                ORDER BY scope DESC, name ASC
            """
            
            rows = self._execute_query(query, (project_key,), fetch='all')
            
            if not rows:
                return {
                    'success': True,
                    'data': [],
                    'message': '사용 가능한 카테고리가 없습니다.'
                }
            
            categories = [self._format_category_data(row) for row in rows if row]
            
            return {
                'success': True,
                'data': categories,
                'message': f'사용 가능한 카테고리 {len(categories)}개 조회 완료'
            }
            
        except Exception as e:
            print(f"❌ [CategoryManager] 프로젝트 카테고리 목록 조회 중 오류: {e}")
            return {
                'success': False,
                'data': [],
                'message': f'카테고리 목록 조회 중 오류: {str(e)}'
            }

    def get_global_categories(self) -> Dict[str, Any]:
        """글로벌 카테고리 목록 조회"""
        try:
            query = """
                SELECT id, name, description, relevant_info_types, mandatory_info_types, scope, project_key
                FROM categories 
                WHERE scope = 'global'
                ORDER BY name ASC
            """
            
            rows = self._execute_query(query, (), fetch='all')
            
            if not rows:
                return {
                    'success': True,
                    'data': [],
                    'message': '글로벌 카테고리가 없습니다.'
                }
            
            categories = [self._format_category_data(row) for row in rows if row]
            
            return {
                'success': True,
                'data': categories,
                'message': f'글로벌 카테고리 {len(categories)}개 조회 완료'
            }
            
        except Exception as e:
            print(f"❌ [CategoryManager] 글로벌 카테고리 조회 중 오류: {e}")
            return {
                'success': False,
                'data': [],
                'message': f'글로벌 카테고리 조회 중 오류: {str(e)}'
            }


# 전역 카테고리 매니저 인스턴스
category_manager = CategoryManager()
