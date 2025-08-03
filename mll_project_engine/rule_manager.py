import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional, Any

class RuleManager:
    def __init__(self, db_path: str):
        self.db_path = db_path

    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def create_rule(self, rule_data: Dict[str, Any]) -> Dict[str, Any]:
        """룰 생성"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 룰 이름 중복 검사 (같은 프로젝트 내에서)
                cursor.execute("""
                    SELECT rule_id FROM rules 
                    WHERE rule_name = ? AND project_key = ?
                """, (rule_data['rule_name'], rule_data.get('project_key')))
                
                if cursor.fetchone():
                    return {
                        'success': False,
                        'message': '이미 존재하는 룰 이름입니다.'
                    }
                
                # 룰 생성
                cursor.execute("""
                    INSERT INTO rules (
                        rule_name, rule_scope, rule_type, project_key, 
                        rule_content, description, is_active, priority_order,
                        application_stage, created_at, updated_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    rule_data['rule_name'],
                    rule_data['rule_scope'],
                    rule_data['rule_type'],
                    rule_data.get('project_key'),
                    rule_data['rule_content'],
                    rule_data.get('description', ''),
                    rule_data.get('is_active', True),
                    rule_data.get('priority_order', 0),
                    rule_data.get('application_stage', 'both'),
                    datetime.now().isoformat(),
                    datetime.now().isoformat()
                ))
                
                rule_id = cursor.lastrowid
                conn.commit()
                
                return {
                    'success': True,
                    'message': '룰이 성공적으로 생성되었습니다.',
                    'rule_id': rule_id
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'룰 생성 중 오류가 발생했습니다: {str(e)}'
            }

    def get_rule(self, rule_id: int) -> Dict[str, Any]:
        """룰 상세 정보 조회"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT * FROM rules WHERE rule_id = ?
                """, (rule_id,))
                
                rule = cursor.fetchone()
                
                if not rule:
                    return {
                        'success': False,
                        'message': '룰을 찾을 수 없습니다.'
                    }
                
                return {
                    'success': True,
                    'rule': dict(rule)
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'룰 조회 중 오류가 발생했습니다: {str(e)}'
            }

    def get_rules_by_project(self, project_key: str) -> Dict[str, Any]:
        """프로젝트별 룰 목록 조회 (글로벌 + 프로젝트 전용)"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 글로벌 룰 + 해당 프로젝트 전용 룰
                cursor.execute("""
                    SELECT * FROM rules 
                    WHERE (rule_scope = 'global' AND project_key IS NULL) 
                        OR (rule_scope = 'project' AND project_key = ?)
                    ORDER BY priority_order DESC, rule_name
                """, (project_key,))
                
                rules = [dict(row) for row in cursor.fetchall()]
                
                return {
                    'success': True,
                    'rules': rules
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'룰 목록 조회 중 오류가 발생했습니다: {str(e)}'
            }

    def get_global_rules(self) -> Dict[str, Any]:
        """글로벌 룰 목록 조회"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute("""
                    SELECT * FROM rules 
                    WHERE rule_scope = 'global' AND project_key IS NULL
                    ORDER BY priority_order DESC, rule_name
                """)
                
                rules = [dict(row) for row in cursor.fetchall()]
                
                return {
                    'success': True,
                    'rules': rules
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'글로벌 룰 조회 중 오류가 발생했습니다: {str(e)}'
            }

    def update_rule(self, rule_id: int, rule_data: Dict[str, Any]) -> Dict[str, Any]:
        """룰 수정"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 룰 존재 확인
                cursor.execute("SELECT * FROM rules WHERE rule_id = ?", (rule_id,))
                existing_rule = cursor.fetchone()
                
                if not existing_rule:
                    return {
                        'success': False,
                        'message': '룰을 찾을 수 없습니다.'
                    }
                
                # 룰 이름 중복 검사 (자기 자신 제외)
                cursor.execute("""
                    SELECT rule_id FROM rules 
                    WHERE rule_name = ? AND project_key = ? AND rule_id != ?
                """, (rule_data['rule_name'], existing_rule['project_key'], rule_id))
                
                if cursor.fetchone():
                    return {
                        'success': False,
                        'message': '이미 존재하는 룰 이름입니다.'
                    }
                
                # 룰 수정
                cursor.execute("""
                    UPDATE rules SET 
                        rule_name = ?, rule_type = ?, rule_content = ?, 
                        description = ?, is_active = ?, priority_order = ?,
                        application_stage = ?, updated_at = ?
                    WHERE rule_id = ?
                """, (
                    rule_data['rule_name'],
                    rule_data['rule_type'],
                    rule_data['rule_content'],
                    rule_data.get('description', ''),
                    rule_data.get('is_active', True),
                    rule_data.get('priority_order', 0),
                    rule_data.get('application_stage', 'both'),
                    datetime.now().isoformat(),
                    rule_id
                ))
                
                conn.commit()
                
                return {
                    'success': True,
                    'message': '룰이 성공적으로 수정되었습니다.'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'룰 수정 중 오류가 발생했습니다: {str(e)}'
            }

    def delete_rule(self, rule_id: int) -> Dict[str, Any]:
        """룰 삭제"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 룰 존재 확인
                cursor.execute("SELECT * FROM rules WHERE rule_id = ?", (rule_id,))
                rule = cursor.fetchone()
                
                if not rule:
                    return {
                        'success': False,
                        'message': '룰을 찾을 수 없습니다.'
                    }
                
                # 프로젝트에서 해당 룰이 사용 중인지 확인
                cursor.execute("SELECT project_key, rule_ids FROM project WHERE rule_ids LIKE ?", (f'%{rule_id}%',))
                projects = cursor.fetchall()
                
                if projects:
                    # 사용 중인 프로젝트에서 룰 ID 제거
                    for project in projects:
                        try:
                            rule_ids = json.loads(project['rule_ids']) if project['rule_ids'] else []
                            if rule_id in rule_ids:
                                rule_ids.remove(rule_id)
                                cursor.execute("UPDATE project SET rule_ids = ? WHERE project_key = ?", 
                                             (json.dumps(rule_ids), project['project_key']))
                        except json.JSONDecodeError:
                            # rule_ids가 JSON이 아닌 경우 빈 배열로 설정
                            cursor.execute("UPDATE project SET rule_ids = ? WHERE project_key = ?", 
                                         ('[]', project['project_key']))
                
                # 룰 삭제
                cursor.execute("DELETE FROM rules WHERE rule_id = ?", (rule_id,))
                conn.commit()
                
                return {
                    'success': True,
                    'message': '룰이 성공적으로 삭제되었습니다.'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'룰 삭제 중 오류가 발생했습니다: {str(e)}'
            }

    def get_applied_rules_for_project(self, project_key: str, pure_content_only: bool = False) -> Dict[str, Any]:
        """프로젝트에 적용된 룰 목록 조회"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 프로젝트 정보 조회
                cursor.execute("SELECT rule_ids FROM project WHERE project_key = ?", (project_key,))
                project = cursor.fetchone()
                
                if not project:
                    return {
                        'success': False,
                        'message': '프로젝트를 찾을 수 없습니다.'
                    }
                
                # 적용된 룰 ID 목록 파싱
                try:
                    rule_ids = json.loads(project['rule_ids']) if project['rule_ids'] else []
                except json.JSONDecodeError:
                    rule_ids = []
                
                if not rule_ids:
                    return {
                        'success': True,
                        'applied_rules': []
                    }
                
                # 룰 상세 정보 조회
                placeholders = ','.join(['?' for _ in rule_ids])
                cursor.execute(f"""
                    SELECT * FROM rules 
                    WHERE rule_id IN ({placeholders})
                    ORDER BY priority_order DESC, rule_name
                """, rule_ids)
                
                rules = []
                for row in cursor.fetchall():
                    rule_dict = dict(row)
                    if pure_content_only:
                        # LLM/프롬프트용 순수 룰 내용만 추출 (문자열만)
                        rule_content = rule_dict.get('rule_content', '')
                        if rule_content:  # 빈 룰은 제외
                            rules.append(rule_content)
                    else:
                        # 전체 메타데이터 포함 (관리용)
                        rules.append(rule_dict)
                
                return {
                    'success': True,
                    'applied_rules': rules
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'적용된 룰 조회 중 오류가 발생했습니다: {str(e)}'
            }

    def get_applied_rules_list(self, project_key: str, pure_content_only: bool = False) -> List[Dict[str, Any]]:
        """프로젝트에 적용된 룰 목록 조회 (직접 리스트 반환 - 프론트엔드 편의용)"""
        try:
            result = self.get_applied_rules_for_project(project_key, pure_content_only)
            if result.get('success'):
                return result.get('applied_rules', [])
            else:
                print(f"❌ [RuleManager] 룰 조회 실패: {result.get('message')}")
                return []
        except Exception as e:
            print(f"❌ [RuleManager] 룰 리스트 조회 중 오류: {e}")
            return []

    def update_project_rules(self, project_key: str, rule_ids: List[int]) -> Dict[str, Any]:
        """프로젝트에 적용할 룰 목록 업데이트"""
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                
                # 프로젝트 존재 확인
                cursor.execute("SELECT project_key FROM project WHERE project_key = ?", (project_key,))
                if not cursor.fetchone():
                    return {
                        'success': False,
                        'message': '프로젝트를 찾을 수 없습니다.'
                    }
                
                # 룰 ID 유효성 검사
                if rule_ids:
                    placeholders = ','.join(['?' for _ in rule_ids])
                    cursor.execute(f"SELECT rule_id FROM rules WHERE rule_id IN ({placeholders})", rule_ids)
                    valid_rule_ids = [row['rule_id'] for row in cursor.fetchall()]
                    
                    # 유효하지 않은 룰 ID가 있는지 확인
                    invalid_ids = set(rule_ids) - set(valid_rule_ids)
                    if invalid_ids:
                        return {
                            'success': False,
                            'message': f'유효하지 않은 룰 ID가 있습니다: {invalid_ids}'
                        }
                    
                    rule_ids = valid_rule_ids
                
                # 프로젝트 룰 업데이트
                cursor.execute("UPDATE project SET rule_ids = ?, updated_at = ? WHERE project_key = ?", 
                             (json.dumps(rule_ids), datetime.now().timestamp(), project_key))
                
                conn.commit()
                
                return {
                    'success': True,
                    'message': '프로젝트 룰이 성공적으로 업데이트되었습니다.'
                }
                
        except Exception as e:
            return {
                'success': False,
                'message': f'프로젝트 룰 업데이트 중 오류가 발생했습니다: {str(e)}'
            }

# 전역 인스턴스
rule_manager = RuleManager("DB/mydb.sqlite3")
