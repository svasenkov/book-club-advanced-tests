import allure

SEEDED_CLUB_TITLE = "Искусство тестирования программ"


@allure.epic("Каталог книжных клубов")
@allure.feature("Категории")
class TestCategories:
    @allure.story("Отображение категорий")
    @allure.title("Страница категорий показывает список категорий")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_categories_page_shows_list(self, categories_page):
        categories_page.open()

        categories_page.expect_opened()
        categories_page.expect_category_visible(0, "Тестирование")
        categories_page.expect_category_visible(1, "Дизайн")

    @allure.story("Навигация по категориям")
    @allure.title("Переход в категорию открывает каталог с её клубами")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_category_page_shows_category_clubs(self, categories_page, category_page):
        categories_page.open()

        categories_page.open_category(0)

        category_page.expect_opened("testing")

        category_page.catalog.search("Искусство тестирования")

        category_page.catalog.expect_club_visible(0, SEEDED_CLUB_TITLE)
