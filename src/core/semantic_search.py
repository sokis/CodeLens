#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语义搜索模块
实现基于 NLP 的语义匹配和规则重排功能
"""

import re
import time
from typing import List, Dict, Any, Tuple, Optional
import yaml
import jieba
import jieba.analyse
from database import CodeDatabase


class SemanticSearchEngine:
    """语义搜索引擎"""
    
    def __init__(self, config_path: str = "config.yaml"):
        """
        初始化搜索引擎
        
        Args:
            config_path: 配置文件路径
        """
        self.config = self._load_config(config_path)
        # 支持两种配置格式：新格式 database.file 和旧格式 db_file
        db_file = self.config.get('database', {}).get('file', self.config.get('db_file', 'search.db'))
        self.db = CodeDatabase(db_file)
        
        # 初始化 spaCy（如果可用）
        self.nlp = None
        self._init_spacy()
        
        # 初始化中文分词
        self._init_jieba()
        
        # 编程相关关键词映射
        self.code_keywords = self._load_code_keywords()
        
        # 搜索规则权重
        self.search_weights = {
            'exact_name_match': 10.0,      # 精确名称匹配
            'partial_name_match': 8.0,     # 部分名称匹配
            'docstring_match': 6.0,        # 文档字符串匹配
            'parameter_match': 5.0,        # 参数匹配
            'body_match': 3.0,             # 函数体匹配
            'semantic_similarity': 4.0,    # 语义相似度
            'keyword_bonus': 2.0,          # 关键词奖励
            'language_preference': 1.0     # 语言偏好
        }
    
    def _load_config(self, config_path: str) -> Dict[str, Any]:
        """
        加载配置文件
        
        Args:
            config_path: 配置文件路径
            
        Returns:
            配置字典
        """
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f)
        except FileNotFoundError:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"配置文件 {config_path} 不存在，使用默认配置")
            return {
                'database': {'file': 'search.db'},
                'search': {'max_results': 10},
                'repository': {'path': '.'}
            }
    
    def _init_spacy(self):
        """初始化 spaCy NLP 模型"""
        try:
            import spacy
            model_name = self.config.get('spacy_model', 'en_core_web_sm')
            self.nlp = spacy.load(model_name)
            import logging
            logger = logging.getLogger(__name__)
            logger.info(f"已加载 spaCy 模型: {model_name}")
        except (ImportError, OSError) as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"spaCy 模型加载失败: {e}")
            logger.info("将使用基础文本匹配功能")
    
    def _init_jieba(self):
        """初始化中文分词"""
        try:
            # 添加编程相关词汇到 jieba 词典
            programming_words = [
                '函数', '方法', '类', '对象', '变量', '参数', '返回值',
                '接口', '模块', '包', '库', '框架', '算法', '数据结构',
                '数据库', '查询', '更新', '删除', '插入', '连接',
                '用户', '登录', '注册', '权限', '认证', '授权',
                '支付', '订单', '商品', '购物车', '结算', '退款'
            ]
            
            for word in programming_words:
                jieba.add_word(word)
            
            import logging
            logger = logging.getLogger(__name__)
            logger.info("已初始化中文分词")
        except Exception as e:
            import logging
            logger = logging.getLogger(__name__)
            logger.warning(f"中文分词初始化失败: {e}")
    
    def _load_code_keywords(self) -> Dict[str, List[str]]:
        """
        加载编程相关关键词映射
        
        Returns:
            关键词映射字典
        """
        return {
            # 数据库操作
            'database': ['db', 'database', 'sql', 'query', 'select', 'insert', 'update', 'delete'],
            'crud': ['create', 'read', 'update', 'delete', 'add', 'get', 'set', 'remove'],
            
            # 用户相关
            'user': ['user', 'account', 'profile', 'login', 'register', 'auth', 'authentication'],
            'permission': ['permission', 'role', 'access', 'authorize', 'grant', 'deny'],
            
            # 业务逻辑
            'payment': ['pay', 'payment', 'charge', 'bill', 'invoice', 'transaction'],
            'order': ['order', 'purchase', 'buy', 'sell', 'cart', 'checkout'],
            'product': ['product', 'item', 'goods', 'catalog', 'inventory'],
            
            # 技术概念
            'api': ['api', 'endpoint', 'route', 'handler', 'controller'],
            'service': ['service', 'business', 'logic', 'process', 'workflow'],
            'util': ['util', 'helper', 'tool', 'common', 'shared'],
            
            # 状态和操作
            'status': ['status', 'state', 'condition', 'flag', 'active', 'inactive'],
            'validation': ['valid', 'validate', 'check', 'verify', 'confirm'],
            'format': ['format', 'parse', 'convert', 'transform', 'serialize']
        }
    
    def search(self, query: str, limit: int = None) -> List[Dict[str, Any]]:
        """
        执行语义搜索
        
        Args:
            query: 搜索查询
            limit: 结果限制
            
        Returns:
            搜索结果列表
        """
        if limit is None:
            limit = self.config.get('max_results', 10)
        
        start_time = time.time()
        
        # 预处理查询
        processed_query = self._preprocess_query(query)
        
        # 从数据库获取候选结果
        candidates = self._get_candidates(processed_query, limit * 3)  # 获取更多候选结果
        
        # 计算相关性分数并重排
        scored_results = self._score_and_rank(query, processed_query, candidates)
        
        # 限制结果数量
        final_results = scored_results[:limit]
        
        # 记录搜索历史
        search_time = time.time() - start_time
        self.db.save_search_history(query, len(final_results), search_time)
        
        return final_results
    
    def _preprocess_query(self, query: str) -> Dict[str, Any]:
        """
        预处理搜索查询
        
        Args:
            query: 原始查询
            
        Returns:
            处理后的查询信息
        """
        # 基础清理
        cleaned_query = query.strip().lower()
        
        # 中文分词
        chinese_tokens = list(jieba.cut(query))
        
        # 英文分词（简单空格分割）
        english_tokens = re.findall(r'\b\w+\b', cleaned_query)
        
        # 提取关键词
        keywords = jieba.analyse.extract_tags(query, topK=10, withWeight=True)
        
        # 检测查询意图
        intent = self._detect_intent(cleaned_query)
        
        # 提取编程概念
        concepts = self._extract_programming_concepts(cleaned_query)
        
        return {
            'original': query,
            'cleaned': cleaned_query,
            'chinese_tokens': chinese_tokens,
            'english_tokens': english_tokens,
            'keywords': keywords,
            'intent': intent,
            'concepts': concepts
        }
    
    def _detect_intent(self, query: str) -> str:
        """
        检测查询意图
        
        Args:
            query: 查询字符串
            
        Returns:
            意图类型
        """
        # 定义意图模式
        intent_patterns = {
            'find_function': [
                r'(哪里|where).*?(函数|function|方法|method)',
                r'(找|find|search).*?(函数|function)',
                r'(如何|how).*?(实现|implement|做|do)'
            ],
            'find_class': [
                r'(哪里|where).*?(类|class)',
                r'(找|find|search).*?(类|class)'
            ],
            'update_operation': [
                r'(更新|update|修改|modify|改|change).*?(状态|status|数据|data)',
                r'(设置|set|置为|mark as)'
            ],
            'create_operation': [
                r'(创建|create|新建|new|添加|add)',
                r'(生成|generate|构建|build)'
            ],
            'delete_operation': [
                r'(删除|delete|移除|remove|清除|clear)'
            ],
            'query_operation': [
                r'(查询|query|获取|get|取|fetch|检索|retrieve)'
            ]
        }
        
        for intent, patterns in intent_patterns.items():
            for pattern in patterns:
                if re.search(pattern, query, re.IGNORECASE):
                    return intent
        
        return 'general'
    
    def _extract_programming_concepts(self, query: str) -> List[str]:
        """
        提取编程概念
        
        Args:
            query: 查询字符串
            
        Returns:
            概念列表
        """
        concepts = []
        
        for concept, keywords in self.code_keywords.items():
            for keyword in keywords:
                if keyword in query:
                    concepts.append(concept)
                    break
        
        return concepts
    
    def _get_candidates(self, processed_query: Dict[str, Any], limit: int) -> List[Dict[str, Any]]:
        """
        从数据库获取候选结果
        
        Args:
            processed_query: 处理后的查询
            limit: 结果限制
            
        Returns:
            候选结果列表
        """
        candidates = []
        
        # 使用不同的搜索策略
        search_terms = [
            processed_query['original'],
            processed_query['cleaned'],
            ' '.join(processed_query['english_tokens']),
            ' '.join(processed_query['chinese_tokens'])
        ]
        
        # 去重搜索词
        unique_terms = list(set(term for term in search_terms if term.strip()))
        
        for term in unique_terms:
            if term.strip():
                # 搜索函数和类
                results = self.db.search_all(term, limit)
                candidates.extend(results)
        
        # 去重候选结果
        seen_ids = set()
        unique_candidates = []
        
        for candidate in candidates:
            key = (candidate['type'], candidate['id'])
            if key not in seen_ids:
                seen_ids.add(key)
                unique_candidates.append(candidate)
        
        return unique_candidates
    
    def _score_and_rank(self, original_query: str, processed_query: Dict[str, Any], 
                       candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        计算相关性分数并排序
        
        Args:
            original_query: 原始查询
            processed_query: 处理后的查询
            candidates: 候选结果
            
        Returns:
            排序后的结果列表
        """
        scored_results = []
        
        for candidate in candidates:
            score = self._calculate_relevance_score(original_query, processed_query, candidate)
            candidate['relevance_score'] = score
            candidate['score_breakdown'] = score  # 用于调试
            scored_results.append(candidate)
        
        # 按分数排序
        scored_results.sort(key=lambda x: x['relevance_score'], reverse=True)
        
        return scored_results
    
    def _calculate_relevance_score(self, original_query: str, processed_query: Dict[str, Any], 
                                 candidate: Dict[str, Any]) -> float:
        """
        计算单个候选结果的相关性分数
        
        Args:
            original_query: 原始查询
            processed_query: 处理后的查询
            candidate: 候选结果
            
        Returns:
            相关性分数
        """
        total_score = 0.0
        
        # 获取候选结果的文本内容
        candidate_texts = self._extract_candidate_texts(candidate)
        
        # 1. 精确名称匹配
        if self._exact_match(processed_query['cleaned'], candidate['name'].lower()):
            total_score += self.search_weights['exact_name_match']
        
        # 2. 部分名称匹配
        elif self._partial_match(processed_query['cleaned'], candidate['name'].lower()):
            total_score += self.search_weights['partial_name_match']
        
        # 3. 文档字符串匹配
        if candidate.get('docstring'):
            doc_score = self._text_similarity(processed_query['cleaned'], 
                                            candidate['docstring'].lower())
            total_score += doc_score * self.search_weights['docstring_match']
        
        # 4. 参数匹配（仅对函数）
        if candidate['type'] == 'function' and candidate.get('parameters'):
            param_text = ' '.join(candidate['parameters']).lower()
            param_score = self._text_similarity(processed_query['cleaned'], param_text)
            total_score += param_score * self.search_weights['parameter_match']
        
        # 5. 函数体匹配
        if candidate.get('body'):
            body_score = self._text_similarity(processed_query['cleaned'], 
                                             candidate['body'].lower())
            total_score += body_score * self.search_weights['body_match']
        
        # 6. 语义相似度（如果 spaCy 可用）
        if self.nlp:
            semantic_score = self._semantic_similarity(original_query, candidate_texts)
            total_score += semantic_score * self.search_weights['semantic_similarity']
        
        # 7. 关键词奖励
        keyword_score = self._keyword_bonus(processed_query, candidate)
        total_score += keyword_score * self.search_weights['keyword_bonus']
        
        # 8. 语言偏好（可配置）
        lang_score = self._language_preference(candidate['language'])
        total_score += lang_score * self.search_weights['language_preference']
        
        return total_score
    
    def _extract_candidate_texts(self, candidate: Dict[str, Any]) -> str:
        """
        提取候选结果的所有文本内容
        
        Args:
            candidate: 候选结果
            
        Returns:
            合并的文本内容
        """
        texts = [candidate['name']]
        
        if candidate.get('docstring'):
            texts.append(candidate['docstring'])
        
        if candidate.get('parameters'):
            texts.extend(candidate['parameters'])
        
        return ' '.join(texts)
    
    def _exact_match(self, query: str, text: str) -> bool:
        """
        检查精确匹配
        
        Args:
            query: 查询字符串
            text: 目标文本
            
        Returns:
            是否精确匹配
        """
        return query == text or query in text.split('_') or query in text.split('.')
    
    def _partial_match(self, query: str, text: str) -> bool:
        """
        检查部分匹配
        
        Args:
            query: 查询字符串
            text: 目标文本
            
        Returns:
            是否部分匹配
        """
        return query in text or any(word in text for word in query.split())
    
    def _text_similarity(self, query: str, text: str) -> float:
        """
        计算文本相似度
        
        Args:
            query: 查询字符串
            text: 目标文本
            
        Returns:
            相似度分数 (0-1)
        """
        if not text:
            return 0.0
        
        # 简单的词汇重叠相似度
        query_words = set(query.split())
        text_words = set(text.split())
        
        if not query_words or not text_words:
            return 0.0
        
        intersection = query_words.intersection(text_words)
        union = query_words.union(text_words)
        
        return len(intersection) / len(union) if union else 0.0
    
    def _semantic_similarity(self, query: str, text: str) -> float:
        """
        计算语义相似度（使用 spaCy）
        
        Args:
            query: 查询字符串
            text: 目标文本
            
        Returns:
            语义相似度分数 (0-1)
        """
        if not self.nlp or not text:
            return 0.0
        
        try:
            query_doc = self.nlp(query)
            text_doc = self.nlp(text)
            
            return query_doc.similarity(text_doc)
        except Exception:
            return 0.0
    
    def _keyword_bonus(self, processed_query: Dict[str, Any], candidate: Dict[str, Any]) -> float:
        """
        计算关键词奖励分数
        
        Args:
            processed_query: 处理后的查询
            candidate: 候选结果
            
        Returns:
            奖励分数
        """
        bonus = 0.0
        
        # 检查编程概念匹配
        for concept in processed_query['concepts']:
            if concept in candidate['name'].lower() or \
               (candidate.get('docstring') and concept in candidate['docstring'].lower()):
                bonus += 1.0
        
        # 检查意图匹配
        intent = processed_query['intent']
        if intent == 'update_operation' and 'update' in candidate['name'].lower():
            bonus += 2.0
        elif intent == 'find_function' and candidate['type'] == 'function':
            bonus += 1.0
        elif intent == 'find_class' and candidate['type'] == 'class':
            bonus += 1.0
        
        return bonus
    
    def _language_preference(self, language: str) -> float:
        """
        计算语言偏好分数
        
        Args:
            language: 编程语言
            
        Returns:
            偏好分数
        """
        # 可以根据项目需要调整语言偏好
        preferences = {
            'python': 1.0,
            'javascript': 0.8,
            'java': 0.6
        }
        
        return preferences.get(language, 0.5)


if __name__ == "__main__":
    # 测试代码
    search_engine = SemanticSearchEngine()
    
    # 测试搜索
    test_queries = [
        "支付状态更新函数",
        "where is payment status updated",
        "用户登录验证",
        "数据库查询方法"
    ]
    
    for query in test_queries:
        print(f"\n搜索: {query}")
        results = search_engine.search(query, limit=3)
        
        for i, result in enumerate(results, 1):
            print(f"  {i}. {result['name']} ({result['type']}) - 分数: {result['relevance_score']:.2f}")
            print(f"     文件: {result['file_path']}")
            if result.get('docstring'):
                print(f"     说明: {result['docstring'][:100]}...")