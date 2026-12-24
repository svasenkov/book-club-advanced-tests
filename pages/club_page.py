import allure
from playwright.sync_api import Page, expect

from pages.navigation import expect_path, open_path


class ClubPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.detail_page = page.get_by_test_id("club-detail-page")
        self.title_text = page.get_by_test_id("club-title-text")
        self.authors_text = page.get_by_test_id("club-authors-text")
        self.description_text = page.get_by_test_id("club-description-text")
        self.telegram_link = page.get_by_test_id("telegram-chat-link")

    def open(self, slug: str) -> None:
        open_path(self.page, f"/clubs/{slug}")

    def expect_opened(self, slug: str) -> None:
        expect_path(self.page, f"/clubs/{slug}")
        with allure.step('Проверить отображение "Страница клуба"'):
            expect(self.detail_page).to_be_visible()

    def expect_title(self, title: str, year: str) -> None:
        with allure.step(f'Проверить отображение "{title}"'):
            expect(self.title_text).to_contain_text(title)
            expect(self.title_text).to_contain_text(f"<{year}>")

    def expect_authors(self, authors: str) -> None:
        with allure.step(f'Проверить отображение "{authors}"'):
            expect(self.authors_text).to_have_text(authors)

    def expect_description(self, description: str) -> None:
        with allure.step(f'Проверить отображение "{description}"'):
            expect(self.description_text).to_have_text(description)

    def expect_telegram_href(self, expected_href: str) -> None:
        with allure.step('Проверить ссылку "Telegram чат"'):
            expect(self.telegram_link).to_be_visible()
            expect(self.telegram_link).to_have_attribute("href", expected_href)

    def expect_members_count(self, count: int) -> None:
        members = self.page.get_by_test_id("club-members-text")
        with allure.step(f'Проверить отображение "Участников: {count}"'):
            expect(members).to_be_visible()
            expect(members).to_contain_text(str(count))

    def back_to_catalog(self) -> None:
        with allure.step('Нажать "Назад"'):
            self.page.get_by_test_id("back-to-catalog-link").click()

    def expect_reviews_section_visible(self) -> None:
        with allure.step('Проверить отображение "Отзывы"'):
            expect(self.page.get_by_test_id("club-reviews-section")).to_be_visible()

    def expect_reviews_empty(self) -> None:
        with allure.step('Проверить отображение "Отзывов пока нет"'):
            expect(self.page.get_by_test_id("reviews-empty-state")).to_be_visible()
