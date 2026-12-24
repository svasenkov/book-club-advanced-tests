import allure
from playwright.sync_api import Page, expect


class NotFoundState:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.state = page.get_by_test_id("not-found-state")
        self.home_link = page.get_by_test_id("not-found-home-link")

    def expect_visible(self, title: str | None = None) -> None:
        with allure.step('Проверить отображение "Страница не найдена"'):
            expect(self.state).to_be_visible()
            if title is not None:
                expect(self.state).to_contain_text(title)

    def go_home(self) -> None:
        with allure.step('Нажать "На главную"'):
            self.home_link.click()
