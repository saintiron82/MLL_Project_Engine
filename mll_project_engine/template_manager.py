"""
템플릿 관리 매니저 - MLL Project Engine
프로젝트 템플릿 CRUD 및 관리 기능
"""
import sqlite3
import os
import json
from datetime import datetime
from typing import List, Dict, Optional, Any


class TemplateManager:
    """템플릿 관리 클래스"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or os.path.join('DB', 'mydb.sqlite3')
        self._memory_cache = {}  # 템플릿 메모리 캐시
        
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
            print(f"❌ [TemplateManager] DB 쿼리 실패: {e}")
            return None

    def create_template(self, name: str, description: str = '', 
                       content: str = '', is_active: bool = True) -> Optional[Dict[str, Any]]:
        """새 템플릿 생성"""
        try:
            # 입력 검증
            if not name or not name.strip():
                print("❌ [TemplateManager] 템플릿 이름이 필요합니다")
                return None
                
            if not content or not content.strip():
                print("❌ [TemplateManager] 템플릿 내용이 필요합니다")
                return None
                
            # 중복 이름 검사
            existing = self.get_template_by_name(name)
            if existing and existing.get('success'):
                print(f"❌ [TemplateManager] 이미 존재하는 템플릿 이름입니다: {name}")
                return None
            
            # 현재 시간
            now = datetime.now().isoformat()
            
            # DB에 삽입
            query = """
                INSERT INTO project_template 
                (name, description, content, is_active, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """
            params = (name.strip(), description.strip(), content.strip(), 
                     is_active, now, now)
            
            conn = self._get_db_connection()
            cursor = conn.cursor()
            cursor.execute(query, params)
            template_id = cursor.lastrowid
            conn.commit()
            conn.close()
            
            if template_id:
                # 생성된 템플릿 정보 반환
                template_data = {
                    'id': template_id,
                    'name': name.strip(),
                    'description': description.strip(),
                    'content': content.strip(),
                    'is_active': is_active,
                    'created_at': now,
                    'updated_at': now
                }
                
                # 캐시 무효화
                self._memory_cache.clear()
                
                print(f"✅ [TemplateManager] 템플릿 생성 성공: {name}")
                return {
                    'success': True,
                    'data': template_data,
                    'message': f'템플릿 "{name}" 생성 완료'
                }
            else:
                print(f"❌ [TemplateManager] 템플릿 생성 실패: {name}")
                return None
                
        except Exception as e:
            print(f"❌ [TemplateManager] 템플릿 생성 중 오류: {e}")
            return None

    def get_template_by_id(self, template_id: int) -> Optional[Dict[str, Any]]:
        """ID로 템플릿 조회"""
        try:
            # 캐시 확인
            cache_key = f"template_id_{template_id}"
            if cache_key in self._memory_cache:
                return self._memory_cache[cache_key]
            
            query = """
                SELECT id, name, description, content, is_active, created_at, updated_at
                FROM project_template 
                WHERE id = ?
            """
            
            result = self._execute_query(query, (template_id,), fetch='one')
            
            if result:
                template_data = {
                    'id': result[0],
                    'name': result[1],
                    'description': result[2],
                    'content': result[3],
                    'is_active': bool(result[4]),
                    'created_at': result[5],
                    'updated_at': result[6]
                }
                
                # 캐시에 저장
                response = {
                    'success': True,
                    'data': template_data,
                    'message': '템플릿 조회 성공'
                }
                self._memory_cache[cache_key] = response
                
                return response
            else:
                return {
                    'success': False,
                    'data': None,
                    'message': f'템플릿을 찾을 수 없습니다 (ID: {template_id})'
                }
                
        except Exception as e:
            print(f"❌ [TemplateManager] 템플릿 조회 실패: {e}")
            return {
                'success': False,
                'data': None,
                'message': f'템플릿 조회 중 오류 발생: {str(e)}'
            }

    def get_template_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """이름으로 템플릿 조회"""
        try:
            query = """
                SELECT id, name, description, content, is_active, created_at, updated_at
                FROM project_template 
                WHERE name = ?
            """
            
            result = self._execute_query(query, (name,), fetch='one')
            
            if result:
                template_data = {
                    'id': result[0],
                    'name': result[1],
                    'description': result[2],
                    'content': result[3],
                    'is_active': bool(result[4]),
                    'created_at': result[5],
                    'updated_at': result[6]
                }
                
                return {
                    'success': True,
                    'data': template_data,
                    'message': '템플릿 조회 성공'
                }
            else:
                return {
                    'success': False,
                    'data': None,
                    'message': f'템플릿을 찾을 수 없습니다 (이름: {name})'
                }
                
        except Exception as e:
            print(f"❌ [TemplateManager] 템플릿 조회 실패: {e}")
            return {
                'success': False,
                'data': None,
                'message': f'템플릿 조회 중 오류 발생: {str(e)}'
            }

    def get_all_templates(self, include_inactive: bool = False) -> Dict[str, Any]:
        """모든 템플릿 조회"""
        try:
            if include_inactive:
                query = """
                    SELECT id, name, description, content, is_active, created_at, updated_at
                    FROM project_template 
                    ORDER BY name ASC
                """
                params = ()
            else:
                query = """
                    SELECT id, name, description, content, is_active, created_at, updated_at
                    FROM project_template 
                    WHERE is_active = 1
                    ORDER BY name ASC
                """
                params = ()
            
            rows = self._execute_query(query, params, fetch='all')
            
            if rows:
                templates = []
                for row in rows:
                    template_data = {
                        'id': row[0],
                        'name': row[1],
                        'description': row[2],
                        'content': row[3],
                        'is_active': bool(row[4]),
                        'created_at': row[5],
                        'updated_at': row[6]
                    }
                    templates.append(template_data)
                
                return {
                    'success': True,
                    'data': templates,
                    'count': len(templates),
                    'message': f'{len(templates)}개의 템플릿 조회 완료'
                }
            else:
                return {
                    'success': True,
                    'data': [],
                    'count': 0,
                    'message': '템플릿이 없습니다'
                }
                
        except Exception as e:
            print(f"❌ [TemplateManager] 전체 템플릿 조회 실패: {e}")
            return {
                'success': False,
                'data': [],
                'count': 0,
                'message': f'템플릿 조회 중 오류 발생: {str(e)}'
            }

    def get_project_template(self, project_key: str) -> Optional[Dict[str, Any]]:
        """프로젝트의 템플릿 조회"""
        try:
            query = """
                SELECT t.id, t.name, t.description, t.content, t.is_active, t.created_at, t.updated_at
                FROM project p
                JOIN project_template t ON p.template_id = t.id
                WHERE p.project_key = ?
            """
            
            result = self._execute_query(query, (project_key,), fetch='one')
            
            if result:
                template_data = {
                    'id': result[0],
                    'name': result[1],
                    'description': result[2],
                    'content': result[3],
                    'is_active': bool(result[4]),
                    'created_at': result[5],
                    'updated_at': result[6]
                }
                
                return {
                    'success': True,
                    'data': template_data,
                    'message': '프로젝트 템플릿 조회 성공'
                }
            else:
                return {
                    'success': False,
                    'data': None,
                    'message': f'프로젝트 템플릿을 찾을 수 없습니다 (프로젝트: {project_key})'
                }
                
        except Exception as e:
            print(f"❌ [TemplateManager] 프로젝트 템플릿 조회 실패: {e}")
            return {
                'success': False,
                'data': None,
                'message': f'프로젝트 템플릿 조회 중 오류 발생: {str(e)}'
            }

    def update_template(self, template_id: int, **kwargs) -> bool:
        """템플릿 정보 업데이트"""
        try:
            # 허용된 필드만 업데이트
            allowed_fields = ['name', 'description', 'content', 'is_active']
            
            update_fields = []
            params = []
            
            for field, value in kwargs.items():
                if field in allowed_fields:
                    update_fields.append(f"{field} = ?")
                    params.append(value)
            
            if not update_fields:
                print("⚠️ [TemplateManager] 업데이트할 필드가 없습니다")
                return False
            
            # updated_at 추가
            update_fields.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(template_id)
            
            query = f"UPDATE project_template SET {', '.join(update_fields)} WHERE id = ?"
            result = self._execute_query(query, tuple(params))
            
            if result and result > 0:
                # 캐시 무효화
                self._memory_cache.clear()
                print(f"✅ [TemplateManager] 템플릿 업데이트 완료: ID {template_id}")
                return True
            else:
                print(f"❌ [TemplateManager] 템플릿 업데이트 실패: ID {template_id}")
                return False
                
        except Exception as e:
            print(f"❌ [TemplateManager] 템플릿 업데이트 중 오류: {e}")
            return False

    def delete_template(self, template_id: int, soft_delete: bool = True) -> bool:
        """템플릿 삭제"""
        try:
            if soft_delete:
                # 소프트 삭제 (is_active를 False로)
                result = self.update_template(template_id, is_active=False)
                if result:
                    print(f"✅ [TemplateManager] 템플릿 비활성화 완료: ID {template_id}")
                return result
            else:
                # 하드 삭제 (실제 삭제)
                query = "DELETE FROM project_template WHERE id = ?"
                result = self._execute_query(query, (template_id,))
                
                if result and result > 0:
                    # 캐시 무효화
                    self._memory_cache.clear()
                    print(f"✅ [TemplateManager] 템플릿 삭제 완료: ID {template_id}")
                    return True
                else:
                    print(f"❌ [TemplateManager] 템플릿 삭제 실패: ID {template_id}")
                    return False
                
        except Exception as e:
            print(f"❌ [TemplateManager] 템플릿 삭제 중 오류: {e}")
            return False

    def clear_cache(self):
        """캐시 초기화"""
        self._memory_cache.clear()
        print("🔄 [TemplateManager] 캐시 초기화 완료")

    def get_template_statistics(self) -> Dict[str, Any]:
        """템플릿 통계 정보"""
        try:
            # 총 템플릿 수
            total_query = "SELECT COUNT(*) FROM project_template"
            total_count = self._execute_query(total_query, (), fetch='one')[0]
            
            # 활성 템플릿 수
            active_query = "SELECT COUNT(*) FROM project_template WHERE is_active = 1"
            active_count = self._execute_query(active_query, (), fetch='one')[0]
            
            # 사용 중인 템플릿 수 (프로젝트에서 참조하는)
            used_query = """
                SELECT COUNT(DISTINCT p.template_id) 
                FROM project p 
                WHERE p.template_id IS NOT NULL
            """
            used_count = self._execute_query(used_query, (), fetch='one')[0]
            
            return {
                'total_templates': total_count,
                'active_templates': active_count,
                'used_templates': used_count,
                'unused_templates': active_count - used_count,
                'cached_templates': len(self._memory_cache)
            }
            
        except Exception as e:
            print(f"❌ [TemplateManager] 통계 조회 실패: {e}")
            return {}

    def __str__(self):
        return f"TemplateManager(cached_templates={len(self._memory_cache)}, db={self.db_path})"
