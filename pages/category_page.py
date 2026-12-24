import allure
from playwright.sync_api import Page

from components.catalog import CatalogSection
from pages.navigation import expect_path


class CategoryPage:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.catalog = CatalogSection(page)

    def expect_opened(self, slug: str) -> None:
        expect_path(self.page, f"/categories/{slug}")

    def expect_club_visible(self, index: int, title: str) -> None:
        with allure.step(f'Проверить клуб "{title}" в категории'):
            self.catalog.expect_loaded()
            self.catalog.expect_club_visible(index, title)
