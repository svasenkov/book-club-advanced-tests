import allure

SEEDED_CLUB_SLUG = "iskusstvo-testirovaniya"
SEEDED_CLUB_TITLE = "Искусство тестирования программ"


@allure.epic("Каталог книжных клубов")
@allure.feature("Каталог")
class TestCatalog:
    @allure.story("Отображение каталога")
    @allure.title("Каталог на главной странице показывает карточки клубов")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_catalog_shows_club_cards(self, home_page, catalog):
        home_page.open()

        catalog.expect_loaded()
        catalog.expect_card_visible(0)

    @allure.story("Поиск")
    @allure.title("Поиск по названию книги находит существующий клуб")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_search_finds_seeded_club(self, home_page, catalog):
        home_page.open()

        catalog.search("Искусство тестирования")

        catalog.expect_loaded()
        catalog.expect_club_visible(0, SEEDED_CLUB_TITLE)

    @allure.story("Поиск")
    @allure.title("Поиск без результатов показывает заглушку")
    @allure.severity(allure.severity_level.NORMAL)
    def test_search_without_results_shows_empty_state(self, home_page, catalog):
        home_page.open()

        catalog.search("несуществующаякнигaxyz123456")

        catalog.expect_empty_state()

    @allure.story("Навигация по каталогу")
    @allure.title("Клик по карточке клуба открывает страницу клуба")
    @allure.severity(allure.severity_level.BLOCKER)
    def test_club_card_opens_club_page(self, home_page, catalog, club_page):
        home_page.open()
        catalog.search("Искусство тестирования")
        catalog.expect_club_visible(0, SEEDED_CLUB_TITLE)

        catalog.open_club(0)

        club_page.expect_opened(SEEDED_CLUB_SLUG)
        club_page.expect_title(SEEDED_CLUB_TITLE, "2020")

    @allure.story("Отображение каталога")
    @allure.title("Переключение режима отображения меняет класс списка")
    @allure.severity(allure.severity_level.MINOR)
    def test_view_mode_switch(self, home_page, catalog):
        home_page.open()
        catalog.expect_loaded()

        catalog.switch_to_grid()

        catalog.expect_grid_mode()
