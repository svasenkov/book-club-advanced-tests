import re

import allure
from playwright.sync_api import Page, expect


class CatalogSection:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.list = page.get_by_test_id("catalog-list")
        self.search_input = page.get_by_test_id("catalog-search-input")
        self.search_button = page.get_by_test_id("catalog-search-button")
        self.empty_state = page.get_by_test_id("catalog-empty-state")
        self.error_state = page.get_by_test_id("catalog-error-state")
        self.view_grid_button = page.get_by_test_id("view-grid-button")
        self.view_list_button = page.get_by_test_id("view-list-button")
        self.all_categories_chip = page.get_by_test_id("all-categories-chip-link")

    def club_card(self, index: int):
        return self.page.get_by_test_id(f"club-card-on-row-{index}-link")

    def club_title(self, index: int):
        return self.page.get_by_test_id(f"club-title-on-row-{index}-text")

    def expect_loaded(self) -> None:
        with allure.step('Проверить отображение "Каталог клубов"'):
            expect(self.list).to_be_visible()

    def expect_card_visible(self, index: int) -> None:
        with allure.step(f"Проверить отображение карточки клуба номер {index}"):
            expect(self.club_card(index)).to_be_visible()

    def expect_club_visible(self, index: int, title: str) -> None:
        with allure.step(f'Проверить отображение клуба "{title}" в каталоге'):
            expect(self.club_title(index)).to_contain_text(title)

    def search(self, query: str) -> None:
        with allure.step(f'Ввести "{query}" в поле "Поиск" и нажать "Найти"'):
            self.search_input.fill(query)
            self.search_button.click()

    def expect_empty_state(self) -> None:
        with allure.step('Проверить отображение "Ничего не найдено"'):
            expect(self.empty_state).to_be_visible()

    def open_club(self, index: int) -> None:
        with allure.step(f"Открыть клуб из карточки номер {index}"):
            self.club_card(index).click()

    def switch_to_grid(self) -> None:
        with allure.step('Переключить каталог в режим "Сетка"'):
            self.view_grid_button.click()

    def switch_to_list(self) -> None:
        with allure.step('Переключить каталог в режим "Список"'):
            self.view_list_button.click()

    def expect_grid_mode(self) -> None:
        with allure.step('Проверить режим отображения "Сетка"'):
            expect(self.list).to_have_class(re.compile("clubs-list--grid"))
