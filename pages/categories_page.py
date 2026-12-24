import allure
from playwright.sync_api import Page, expect

from pages.navigation import expect_path, open_path


class CategoriesPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.title_text = page.get_by_test_id("categories-title-text")
        self.empty_text = page.get_by_test_id("categories-empty-text")

    def open(self) -> None:
        open_path(self.page, "/categories")

    def expect_opened(self) -> None:
        expect_path(self.page, "/categories")
        with allure.step('Проверить отображение "Категории"'):
            expect(self.title_text).to_have_text("Категории")

    def category_link(self, index: int):
        return self.page.get_by_test_id(f"category-on-row-{index}-link")

    def expect_category_visible(self, index: int, name: str) -> None:
        with allure.step(f'Проверить отображение категории "{name}"'):
            expect(self.category_link(index)).to_be_visible()
            expect(self.category_link(index)).to_have_text(name)

    def open_category(self, index: int) -> None:
        with allure.step(f"Открыть категорию номер {index}"):
            self.category_link(index).click()
