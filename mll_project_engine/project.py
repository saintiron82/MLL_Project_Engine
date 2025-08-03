"""
프로젝트 엔티티 클래스 - MLL Project Engine
완전한 독립 패키지 버전
"""
import sqlite3
import json
import os
from typing import Optional, Dict, Any
from datetime import datetime


class Project:
    """프로젝트 엔티티 - 독립 패키지 버전"""
    
    def __init__(self, project_data: dict, db_path: str = None):
        """
        프로젝트 초기화
        
        Args:
            project_data: 프로젝트 데이터 딕셔너리
            db_path: 데이터베이스 경로 (독립 패키지용)
        """
        # 기본 프로젝트 정보
        self.project_key = project_data.get('project_key')
        self.name = project_data.get('name')
        self.description = project_data.get('description')
        self.rule_ids = project_data.get('rule_ids', [])
        self.created_at = project_data.get('created_at')
        self.updated_at = project_data.get('updated_at')
        self.type = project_data.get('type')
        self.created_by_user_id = project_data.get('created_by_user_id')
        self.template_id = project_data.get('template_id')
        self.status = project_data.get('status')
        self.is_approved = project_data.get('is_approved', False)
        self.owner_name = project_data.get('owner_name')
        self.role = project_data.get('role')
        
        # 안전 설정
        print(f"🏗️  [Project.__init__] 안전설정 생성자 시작:")
        print(f"  - project_data.get('safety_harassment'): '{project_data.get('safety_harassment')}' (type: {type(project_data.get('safety_harassment'))})")
        
        self.safety_harassment = self._convert_safety_setting(project_data.get('safety_harassment'), 'BLOCK_MEDIUM_AND_ABOVE')
        self.safety_hate_speech = self._convert_safety_setting(project_data.get('safety_hate_speech'), 'BLOCK_MEDIUM_AND_ABOVE')
        self.safety_sexually_explicit = self._convert_safety_setting(project_data.get('safety_sexually_explicit'), 'BLOCK_MEDIUM_AND_ABOVE')
        self.safety_dangerous_content = self._convert_safety_setting(project_data.get('safety_dangerous_content'), 'BLOCK_MEDIUM_AND_ABOVE')
        
        print(f"  - 변환 후 harassment: '{self.safety_harassment}'")
        
        # 데이터베이스 경로 설정 (독립 패키지용)
        self.db_path = db_path or os.path.join('DB', 'mydb.sqlite3')
        
        # Manager들 초기화 (의존성 주입)
        from .category_manager import CategoryManager
        from .rule_manager import RuleManager
        from .template_manager import TemplateManager
        
        self.category_manager = CategoryManager(self.db_path)
        self.rule_manager = RuleManager(self.db_path)
        self.template_manager = TemplateManager(self.db_path)
        
        # 캐시 변수들
        self._categories_cache = None
        self._rules_cache = None 
        self._template_content_cache = None
        
    def _convert_safety_setting(self, value: Any, default: str) -> str:
        """안전 설정 값을 문자열로 변환"""
        if value is None:
            return default
        if isinstance(value, str):
            return value
        if isinstance(value, bool):
            return 'BLOCK_MEDIUM_AND_ABOVE' if value else 'BLOCK_NONE'
        return str(value)
    
    def get_db_connection(self):
        """데이터베이스 연결 반환"""
        return sqlite3.connect(self.db_path)
    
    def to_dict(self) -> dict:
        """프로젝트 정보를 딕셔너리로 변환"""
        return {
            'project_key': self.project_key,
            'name': self.name,
            'description': self.description,
            'rule_ids': self.rule_ids,
            'created_at': self.created_at,
            'updated_at': self.updated_at,
            'type': self.type,
            'created_by_user_id': self.created_by_user_id,
            'template_id': self.template_id,
            'status': self.status,
            'is_approved': self.is_approved,
            'owner_name': self.owner_name,
            'role': self.role,
            'safety_harassment': self.safety_harassment,
            'safety_hate_speech': self.safety_hate_speech,
            'safety_sexually_explicit': self.safety_sexually_explicit,
            'safety_dangerous_content': self.safety_dangerous_content,
        }
    
    def _get_template_content(self) -> Optional[str]:
        """템플릿 내용 조회 (캐시 지원) - TemplateManager 활용"""
        if self._template_content_cache is not None:
            return self._template_content_cache
        
        try:
            # TemplateManager를 통해 프로젝트 템플릿 조회
            result = self.template_manager.get_project_template(self.project_key)
            
            if result.get('success') and result.get('data'):
                template_data = result['data']
                content = template_data.get('content')
                
                if content:
                    self._template_content_cache = content
                    return content
                else:
                    print(f"⚠️ [Project] 템플릿 내용이 비어있습니다: {self.project_key}")
                    return None
            else:
                print(f"⚠️ [Project] TemplateManager에서 템플릿 조회 실패: {result.get('message', 'Unknown error')}")
                return None
                
        except Exception as e:
            print(f"❌ [Project] TemplateManager를 통한 템플릿 조회 실패: {e}")
            return None
    
    def _get_categories_json(self) -> str:
        """프로젝트 카테고리들을 JSON 형태로 반환 (캐시 지원) - CategoryManager 활용"""
        if self._categories_cache is not None:
            return self._categories_cache
            
        try:
            # CategoryManager를 통해 프로젝트별 카테고리 조회
            result = self.category_manager.get_categories_by_project(self.project_key)
            
            if result.get('success') and result.get('data'):
                categories = result['data']
                
                # JSON 형태로 변환 (프롬프트용 형식)
                categories_for_prompt = []
                for cat in categories:
                    category = {
                        "category_id": cat.get('id'),
                        "category_name": cat.get('name'),
                        "category_description": cat.get('description', ''),
                        "relevant_info_types": cat.get('relevant_info_types', []),
                        "mandatory_info_types": cat.get('mandatory_info_types', [])
                    }
                    categories_for_prompt.append(category)
                
                self._categories_cache = json.dumps(categories_for_prompt, ensure_ascii=False, indent=2)
                return self._categories_cache
            else:
                print(f"⚠️ [Project] CategoryManager에서 카테고리 조회 실패: {result.get('message', 'Unknown error')}")
                return "[]"
            
        except Exception as e:
            print(f"❌ [Project] CategoryManager를 통한 카테고리 조회 실패: {e}")
            return "[]"
    
    def _get_rules_json(self) -> str:
        """프로젝트 룰들을 JSON 형태로 반환 (캐시 지원) - RuleManager 활용"""
        if self._rules_cache is not None:
            return self._rules_cache
            
        try:
            # RuleManager를 통해 프로젝트별 룰 조회
            result = self.rule_manager.get_rules_by_project(self.project_key)
            
            if result.get('success') and result.get('rules'):
                rules = result['rules']
                
                # JSON 형태로 변환 (프롬프트용 형식)
                rules_for_prompt = []
                for rule in rules:
                    rule_data = {
                        "rule_id": rule.get('rule_id'),
                        "rule_name": rule.get('rule_name'),
                        "rule_description": rule.get('description', ''),
                        "rule_content": rule.get('rule_content', '')
                    }
                    rules_for_prompt.append(rule_data)
                
                self._rules_cache = json.dumps(rules_for_prompt, ensure_ascii=False, indent=2)
                return self._rules_cache
            else:
                print(f"⚠️ [Project] RuleManager에서 룰 조회 실패: {result.get('message', 'Unknown error')}")
                return "[]"
            
        except Exception as e:
            print(f"❌ [Project] RuleManager를 통한 룰 조회 실패: {e}")
            return "[]"
    
    def get_classification_prompt(self) -> str:
        """프로젝트별 분류 프롬프트 생성"""
        try:
            template_content = self._get_template_content()
            if not template_content:
                print(f"⚠️ [Project] 템플릿 내용이 없습니다: {self.project_key}")
                return ""
            
            # template_content 자체가 치환할 프롬프트 형식
            prompt_format = template_content
            
            # 카테고리와 룰 정보 가져오기
            categories_json = self._get_categories_json()
            rules_json = self._get_rules_json()
            
            # 템플릿 치환
            final_prompt = prompt_format.replace("{{categories}}", categories_json)
            final_prompt = final_prompt.replace("{{rules}}", rules_json)
            final_prompt = final_prompt.replace("{{project_key}}", self.project_key or "")
            final_prompt = final_prompt.replace("{{project_name}}", self.name or "")
            
            return final_prompt
            
        except Exception as e:
            print(f"❌ [Project] 분류 프롬프트 생성 실패: {e}")
            return ""
    
    def invalidate_cache(self):
        """캐시 무효화"""
        self._categories_cache = None
        self._rules_cache = None
        self._template_content_cache = None
        print(f"🔄 [Project] 캐시 무효화 완료: {self.project_key}")
    
    def update_project_info(self, **kwargs):
        """프로젝트 정보 업데이트"""
        for key, value in kwargs.items():
            if hasattr(self, key):
                setattr(self, key, value)
        
        # 캐시 무효화
        self.invalidate_cache()
        print(f"🔄 [Project] 프로젝트 정보 업데이트 완료: {self.project_key}")
    
    def get_template_info(self) -> dict:
        """템플릿 정보 요약 반환"""
        try:
            categories_json = self._get_categories_json()
            rules_json = self._get_rules_json()
            
            categories = json.loads(categories_json) if categories_json != "[]" else []
            rules = json.loads(rules_json) if rules_json != "[]" else []
            
            return {
                'categories_count': len(categories),
                'rules_count': len(rules),
                'has_template': self._get_template_content() is not None,
                'template_id': self.template_id
            }
        except Exception as e:
            print(f"❌ [Project] 템플릿 정보 요약 실패: {e}")
            return {
                'categories_count': 0,
                'rules_count': 0,
                'has_template': False,
                'template_id': None
            }

    def __str__(self):
        return f"Project(key={self.project_key}, name={self.name}, type={self.type})"
    
    def __repr__(self):
        return self.__str__()
