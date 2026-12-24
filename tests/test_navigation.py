import allure


@allure.epic("Каталог книжных клубов")
@allure.feature("Навигация")
class TestNavigation:
    @allure.story("Страница 404")
    @allure.title("Несуществующий путь показывает страницу 404")
    @allure.severity(allure.severity_level.NORMAL)
    def test_unknown_path_shows_not_found(self, page, not_found_state):
        page.goto("/some/path/that/does/not/exist")
        page.get_by_test_id("splash-screen").wait_for(state="hidden")

        not_found_state.expect_visible()

    @allure.story("Страница 404")
    @allure.title('Кнопка "На главную" возвращает на главную страницу')
    @allure.severity(allure.severity_level.MINOR)
    def test_not_found_home_link(self, page, not_found_state, home_page, catalog):
        page.goto("/some/path/that/does/not/exist")
        page.get_by_test_id("splash-screen").wait_for(state="hidden")
        not_found_state.expect_visible()

        not_found_state.go_home()

        home_page.expect_opened()
        catalog.expect_loaded()

    @allure.story("Главная страница")
    @allure.title("Главная страница показывает hero-блок")
    @allure.severity(allure.severity_level.NORMAL)
    def test_home_page_shows_hero(self, home_page):
        home_page.open()

        home_page.expect_opened()
        assert home_page.hero_title.is_visible()
