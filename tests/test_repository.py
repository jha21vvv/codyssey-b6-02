import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from database import Base
from repositories.word_repository import WordRepository


class TestWordRepository(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = create_engine(
            "sqlite:///:memory:",
            connect_args={"check_same_thread": False},
        )
        Base.metadata.create_all(bind=self.engine)
        self.SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=self.engine,
        )
        self.db = self.SessionLocal()
        self.repo = WordRepository(self.db)

    def tearDown(self) -> None:
        self.db.close()
        Base.metadata.drop_all(bind=self.engine)
        self.engine.dispose()

    def test_create_and_find_by_id(self) -> None:
        created = self.repo.create(
            term="ephemeral",
            part_of_speech="형용사",
            meaning="수명이 아주 짧은, 덧없는",
            example="Fashion trends are often ephemeral.",
        )
        self.assertIsNotNone(created.id)
        self.assertEqual(created.term, "ephemeral")
        self.assertEqual(self.repo.count_all(), 1)

        found = self.repo.find_by_id(created.id)
        self.assertIsNotNone(found)
        self.assertEqual(found.meaning, "수명이 아주 짧은, 덧없는")

    def test_find_all_newest_first_and_search_filter(self) -> None:
        w1 = self.repo.create("resilient", "형용사", "회복력 있는", "Children are resilient.")
        w2 = self.repo.create("serendipity", "명사", "뜻밖의 행운", "Meeting you was pure serendipity.")
        w3 = self.repo.create("ubiquitous", "형용사", "어디에나 있는", "Smartphones are ubiquitous.")

        all_words = self.repo.find_all()
        self.assertEqual([w.id for w in all_words], [w3.id, w2.id, w1.id])

        # 대소문자 무시 영단어 검색
        by_term = self.repo.find_all(query="SEREN")
        self.assertEqual([w.term for w in by_term], ["serendipity"])

        # 한글 뜻 검색
        by_meaning = self.repo.find_all(query="회복력")
        self.assertEqual([w.term for w in by_meaning], ["resilient"])

        # 예문 검색
        by_example = self.repo.find_all(query="Smartphones")
        self.assertEqual([w.term for w in by_example], ["ubiquitous"])

    def test_update_and_delete(self) -> None:
        created = self.repo.create("lucid", "형용사", "명쾌한", "")
        updated = self.repo.update(
            word=created,
            term="lucid",
            part_of_speech="형용사",
            meaning="명쾌한, 명료한",
            example="She gave a lucid explanation.",
        )
        self.assertEqual(updated.meaning, "명쾌한, 명료한")
        self.assertEqual(updated.example, "She gave a lucid explanation.")

        self.repo.delete(updated)
        self.assertIsNone(self.repo.find_by_id(created.id))
        self.assertEqual(self.repo.count_all(), 0)


if __name__ == "__main__":
    unittest.main()
