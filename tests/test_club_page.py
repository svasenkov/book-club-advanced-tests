import re

import allure
from playwright.sync_api import expect

SEEDED_CLUB_SLUG = "iskusstvo-testirovaniya"
SEEDED_CLUB_TITLE = "Искусство тестирования программ"
SEEDED_CLUB_AUTHORS = "Гленфорд Майерс, Кори Сандлер, и Том Баджетт"


@allure.epic("Каталог книжных клубов")
@allure.feature("Страница клуба")
class TestClubPage:
    @allure.story("Отображение страницы клуба")
    @allure.title("Страница клуба показывает данные книги")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_club_page_shows_book_details(self, club_page):
        club_page.open(SEEDED_CLUB_SLUG)

        club_page.expect_opened(SEEDED_CLUB_SLUG)
        club_page.expect_title(SEEDED_CLUB_TITLE, "2020")
        club_page.expect_authors(SEEDED_CLUB_AUTHORS)
        club_page.expect_telegram_href("https://t.me/")

    @allure.story("Отображение страницы клуба")
    @allure.title("Страница клуба показывает счётчик участников и секцию отзывов")
    @allure.severity(allure.severity_level.NORMAL)
    def test_club_page_shows_members_and_reviews(self, club_page):
        club_page.open(SEEDED_CLUB_SLUG)

        club_page.expect_members_count(1)
        club_page.expect_reviews_section_visible()

    @allure.story("Навигация")
    @allure.title('Кнопка "Назад" возвращает в каталог')
    @allure.severity(allure.severity_level.NORMAL)
    def test_back_button_returns_to_catalog(self, page, club_page, catalog):
        club_page.open(SEEDED_CLUB_SLUG)

        club_page.back_to_catalog()

        with allure.step("Проверить возврат в каталог"):
            expect(page).to_have_url(re.compile(r"/#catalog$"))
            catalog.expect_loaded()

    @allure.story("Отображение страницы клуба")
    @allure.title("Несуществующий клуб показывает заглушку")
    @allure.severity(allure.severity_level.NORMAL)
    def test_missing_club_shows_not_found(self, club_page, not_found_state):
        club_page.open("club-which-does-not-exist-xyz")

        not_found_state.expect_visible("Клуб не найден")
