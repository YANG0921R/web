#!/usr/bin/env python3
"""
从 localStorage JSON 导出文件迁移题目数据到 SQLite 数据库。

用法:
    python scripts/migrate_from_localstorage.py [input_file] [db_url]

参数:
    input_file   JSON 数据文件路径 (默认: ../data/questions_export.json)
    db_url       数据库连接 URL (默认: 使用 app.config 中的 DATABASE_URL)

JSON 格式支持:
    - 顶层数组: 直接作为题目列表
    - 顶层对象: 支持 questions/data, categories, streak 字段
"""

import sys
import os
import json
from datetime import datetime

import sqlalchemy
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime, JSON
from sqlalchemy.orm import sessionmaker, declarative_base

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.config import DATABASE_URL as CONFIG_DATABASE_URL

FIELD_MAP = {
    'isWrong': 'is_wrong',
    'createdAt': 'created_at',
}


def resolve_input_path(input_arg: str) -> str:
    if os.path.isabs(input_arg):
        return input_arg
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(script_dir, input_arg))


def load_json(file_path: str) -> dict:
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def map_question_fields(raw: dict) -> dict:
    mapped = {}
    for key, value in raw.items():
        db_key = FIELD_MAP.get(key, key)
        mapped[db_key] = value
    return mapped


def parse_created_at(value) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value
    try:
        return datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None


def import_questions(session, orm_class, questions: list) -> int:
    count = 0
    for raw in questions:
        mapped = map_question_fields(raw)
        created_at = parse_created_at(mapped.get('created_at'))

        question = orm_class(
            type=mapped.get('type', 'single'),
            category=mapped.get('category', '未分类'),
            stem=mapped.get('stem', ''),
            options=mapped.get('options', []),
            answer=mapped.get('answer', ''),
            explanation=mapped.get('explanation', ''),
            mastery=mapped.get('mastery', 0),
            is_wrong=mapped.get('is_wrong', False),
            practiced=mapped.get('practiced', False),
        )
        if created_at is not None:
            question.created_at = created_at

        session.add(question)
        count += 1

    session.commit()
    return count


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    default_input = os.path.join(script_dir, '..', 'data', 'questions_export.json')

    args = sys.argv[1:]
    input_path = resolve_input_path(args[0]) if len(args) > 0 else default_input
    db_url = args[1] if len(args) > 1 else CONFIG_DATABASE_URL

    print(f"输入文件: {input_path}")
    print(f"数据库 URL: {db_url}")
    print()

    if not os.path.exists(input_path):
        print(f"错误: 文件不存在 - {input_path}")
        sys.exit(1)

    raw_data = load_json(input_path)

    questions = []
    extra_categories = []
    streak_data = None

    if isinstance(raw_data, list):
        questions = raw_data
    elif isinstance(raw_data, dict):
        questions = raw_data.get('questions', raw_data.get('data', []))
        extra_categories = raw_data.get('categories', [])
        streak_data = raw_data.get('streak')
    else:
        print("错误: 不支持的 JSON 格式，期望数组或对象")
        sys.exit(1)

    if not questions:
        print("未找到题目数据，退出。")
        sys.exit(0)

    db_path = db_url.replace('sqlite:///', '')
    if db_path != db_url:
        os.makedirs(os.path.dirname(db_path), exist_ok=True)

    engine = create_engine(db_url, connect_args={'check_same_thread': False}, echo=False)
    Base = declarative_base()

    class QuestionORM(Base):
        __tablename__ = 'questions'

        id = Column(Integer, primary_key=True, autoincrement=True)
        type = Column(String(20), nullable=False, default='single')
        category = Column(String(50), nullable=False, default='未分类')
        stem = Column(String(2000), nullable=False)
        options = Column(JSON, nullable=False, default=list)
        answer = Column(String(500), nullable=False, default='')
        explanation = Column(String(2000), nullable=False, default='')
        mastery = Column(Integer, nullable=False, default=0)
        is_wrong = Column(Boolean, nullable=False, default=False)
        practiced = Column(Boolean, nullable=False, default=False)
        created_at = Column(DateTime, nullable=False, server_default=sqlalchemy.sql.func.now())

    Base.metadata.create_all(bind=engine)
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = SessionLocal()

    try:
        question_count = import_questions(session, QuestionORM, questions)

        categories_from_data = sorted(set(
            q.get('category', '未分类') for q in questions if q.get('category')
        ))

        all_categories = categories_from_data
        if extra_categories:
            parsed_extra = []
            for cat in extra_categories:
                if isinstance(cat, dict):
                    name = cat.get('name', cat.get('category', ''))
                else:
                    name = str(cat)
                if name:
                    parsed_extra.append(name)
            all_categories = sorted(set(categories_from_data + parsed_extra))

        print("=" * 50)
        print("迁移完成!")
        print("=" * 50)
        print(f"  导入题目:     {question_count} 条")
        print(f"  涉及分类:     {len(all_categories)} 个")
        if all_categories:
            print(f"  分类列表:     {', '.join(all_categories)}")
        if streak_data is not None:
            print(f"  连续学习天数: {streak_data}")
        print("=" * 50)

    except Exception as e:
        session.rollback()
        print(f"迁移失败: {e}")
        sys.exit(1)
    finally:
        session.close()


if __name__ == '__main__':
    main()
