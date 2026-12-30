from datetime import datetime
import unittest
from unittest.mock import MagicMock

from models.word import Word
from schemas.word import WordRead
from services.word_service import WordNotFoundError, WordService, WordValidationError


class TestWordServiceWithMock(unittest.TestCase):
    def setUp(self) -> None:
        self.mock_repo = MagicMock()
        self.service = WordService(self.mock_repo)

    @staticmethod
    def _sample_orm_word(word_id: int = 1) -> Word:
        return Word(
            id=word_id,
            term="ephemeral",
            part_of_speech="형용사",
            meaning="덧없는",
            example="Beauty is ephemeral.",
            created_at=datetime(2026, 12, 30, 19, 30, 0),
        )

    def test_list_words_strips_query_and_returns_dtos(self) -> None:
        self.mock_repo.find_all.return_value = [self._sample_orm_word(1)]

        result = self.service.list_words(query="  ephemeral  ")

        self.mock_repo.find_all.assert_called_once_with(query="ephemeral")
        self.assertEqual(len(result), 1)
        self.assertIsInstance(result[0], WordRead)
        self.assertEqual(result[0].term, "ephemeral")

    def test_get_word_not_found_raises(self) -> None:
        self.mock_repo.find_by_id.return_value = None

        with self.assertRaises(WordNotFoundError) as ctx:
            self.service.get_word(999)

        self.assertEqual(ctx.exception.word_id, 999)

    def test_create_word_success_trims_whitespace(self) -> None:
        self.mock_repo.create.return_value = self._sample_orm_word(10)

        created = self.service.create_word(
            term="  ephemeral  ",
            part_of_speech="형용사",
            meaning="  덧없는  ",
            example="  Beauty is ephemeral.  ",
        )

        self.mock_repo.create.assert_called_once_with(
            term="ephemeral",
            part_of_speech="형용사",
            meaning="덧없는",
            example="Beauty is ephemeral.",
        )
        self.assertIsInstance(created, WordRead)
        self.assertEqual(created.id, 10)

    def test_create_word_validation_errors(self) -> None:
        with self.assertRaises(WordValidationError) as ctx:
            self.service.create_word(
                term="   ",
                part_of_speech="없는품사",
                meaning="",
                example="x" * 1001,
            )

        self.assertIn("term", ctx.exception.errors)
        self.assertIn("meaning", ctx.exception.errors)
        self.assertIn("part_of_speech", ctx.exception.errors)
        self.assertIn("example", ctx.exception.errors)
        self.mock_repo.create.assert_not_called()

    def test_create_word_term_and_meaning_length_limits(self) -> None:
        with self.assertRaises(WordValidationError) as ctx:
            self.service.create_word(
                term="a" * 101,
                part_of_speech="명사",
                meaning="가" * 301,
                example="",
            )

        self.assertIn("term", ctx.exception.errors)
        self.assertIn("meaning", ctx.exception.errors)

    def test_update_word_not_found_and_success(self) -> None:
        self.mock_repo.find_by_id.return_value = None
        with self.assertRaises(WordNotFoundError):
            self.service.update_word(404, "test", "명사", "테스트", "")

        existing = self._sample_orm_word(5)
        self.mock_repo.find_by_id.return_value = existing
        self.mock_repo.update.return_value = existing

        updated = self.service.update_word(5, "ephemeral", "형용사", "덧없는", "예문")
        self.assertIsInstance(updated, WordRead)
        self.mock_repo.update.assert_called_once()

    def test_delete_word_not_found_and_success(self) -> None:
        self.mock_repo.find_by_id.return_value = None
        with self.assertRaises(WordNotFoundError):
            self.service.delete_word(404)

        existing = self._sample_orm_word(7)
        self.mock_repo.find_by_id.return_value = existing
        self.service.delete_word(7)
        self.mock_repo.delete.assert_called_once_with(existing)


if __name__ == "__main__":
    unittest.main()
