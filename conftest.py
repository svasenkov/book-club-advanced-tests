import os
from collections.abc import Iterator
from urllib.parse import quote, urljoin, urlsplit

import allure
import pytest
from playwright.sync_api import expect
from mimesis import Field
from mimesis.locales import Locale
from mimesis.random import Random
from slugify import slugify

from api.client import Client
from api.configuration import Configuration
from clients.http.book_club import (
    AuthApi,
    CategoriesApi,
    ClubsApi,
    ReviewsApi,
    ServiceApi,
)
from components.add_book_form import BookData, BookForm
from components.catalog import CatalogSection
from components.not_found import NotFoundState
from components.toast_notification import ToastNotification
from pages.categories_page import CategoriesPage
from pages.category_page import CategoryPage
from pages.club_page import ClubPage
from pages.home_page import HomePage

BASE_URL = os.getenv("BASE_URL", "http://localhost")
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")
AUTHENTIK_URL = os.getenv("AUTHENTIK_URL", "http://localhost:9000")
AUTHENTIK_TOKEN = os.getenv("AUTHENTIK_TOKEN", "book-club-dev-token")

# Ceilings for element/navigation waits. They never slow down a passing run,
# but a remote stand behind a lossy link needs more than the 5s defaults.
EXPECT_TIMEOUT_MS = float(os.getenv("EXPECT_TIMEOUT_MS", "30000"))
ACTION_TIMEOUT_MS = float(os.getenv("ACTION_TIMEOUT_MS", "30000"))
NAVIGATION_TIMEOUT_MS = float(os.getenv("NAVIGATION_TIMEOUT_MS", "60000"))

REGISTRATION_FLOW_SLUG = "book-club-registration"
ACCESS_TOKEN_COOKIE = "book_club_access_token"

_ru = Field(Locale.RU)
_en = Field(Locale.EN)


@pytest.fixture
def book_factory(delete_club):
    def make_book(
        *,
        title: str | None = None,
        authors: str | None = None,
        year: str | None = None,
        description: str | None = None,
        telegram_link: str | None = None,
        slug: str | None = None,
    ) -> BookData:
        suffix = Random().generate_string_by_mask("@@@@####").lower()
        if title is None:
            title = f"{' '.join(_en('text.words', quantity=3)).title()} {suffix}"
        book_slug = slug if slug is not None else slugify(title)
        if book_slug:
            delete_club(book_slug)
        return BookData(
            title=title,
            authors=authors if authors is not None else _ru("person.full_name"),
            year=(
                year
                if year is not None
                else str(_ru("datetime.year", minimum=1950, maximum=2024))
            ),
            description=(
                description if description is not None else _ru("text.sentence")
            ),
            telegram_link=(
                telegram_link
                if telegram_link is not None
                else f"https://t.me/{_en('internet.slug').split('-')[0]}_{suffix}"
            ),
            slug=book_slug,
        )

    return make_book


@pytest.fixture(autouse=True)
def configure_page_timeouts(page) -> None:
    page.set_default_timeout(ACTION_TIMEOUT_MS)
    page.set_default_navigation_timeout(NAVIGATION_TIMEOUT_MS)
    expect.set_options(timeout=EXPECT_TIMEOUT_MS)


@pytest.fixture
def home_page(page) -> HomePage:
    return HomePage(page)


@pytest.fixture
def club_page(page) -> ClubPage:
    return ClubPage(page)


@pytest.fixture
def book_form(page) -> BookForm:
    return BookForm(page)


@pytest.fixture
def toast(page) -> ToastNotification:
    return ToastNotification(page)


@pytest.fixture
def catalog(page) -> CatalogSection:
    return CatalogSection(page)


@pytest.fixture
def not_found_state(page) -> NotFoundState:
    return NotFoundState(page)


@pytest.fixture
def categories_page(page) -> CategoriesPage:
    return CategoriesPage(page)


@pytest.fixture
def category_page(page) -> CategoryPage:
    return CategoryPage(page)


@pytest.fixture(scope="session")
def api_token() -> Iterator[str]:
    username, token = _create_test_user()
    yield token
    _delete_authentik_user(username)


@pytest.fixture(scope="session")
def api_configuration() -> Configuration:
    return Configuration(base_url=API_BASE_URL)


@pytest.fixture(scope="session")
def authorized_api_configuration(api_token) -> Configuration:
    return Configuration(
        base_url=API_BASE_URL,
        headers={"Authorization": f"Bearer {api_token}"},
    )


@pytest.fixture
def api_client(api_configuration):
    with Client(configuration=api_configuration) as client:
        yield client


@pytest.fixture
def authorized_api_client(authorized_api_configuration):
    with Client(configuration=authorized_api_configuration) as client:
        yield client


@pytest.fixture
def auth_api(api_client) -> AuthApi:
    return AuthApi(api_client)


@pytest.fixture
def authorized_auth_api(authorized_api_client) -> AuthApi:
    return AuthApi(authorized_api_client)


@pytest.fixture
def categories_api(api_client) -> CategoriesApi:
    return CategoriesApi(api_client)


@pytest.fixture
def authorized_categories_api(authorized_api_client) -> CategoriesApi:
    return CategoriesApi(authorized_api_client)


@pytest.fixture
def clubs_api(api_client) -> ClubsApi:
    return ClubsApi(api_client)


@pytest.fixture
def authorized_clubs_api(authorized_api_client) -> ClubsApi:
    return ClubsApi(authorized_api_client)


@pytest.fixture
def reviews_api(api_client) -> ReviewsApi:
    return ReviewsApi(api_client)


@pytest.fixture
def authorized_reviews_api(authorized_api_client) -> ReviewsApi:
    return ReviewsApi(authorized_api_client)


@pytest.fixture
def service_api(api_client) -> ServiceApi:
    return ServiceApi(api_client)


@pytest.fixture
def authorized_service_api(authorized_api_client) -> ServiceApi:
    return ServiceApi(authorized_api_client)


@pytest.fixture
def delete_club(authorized_clubs_api):
    slugs: list[str] = []

    yield slugs.append

    for slug in reversed(slugs):
        with allure.step(f'Удалить клуб "{slug}" через API'):
            response = authorized_clubs_api.delete_api_v1_clubs_slug(
                slug=slug,
                raise_for_status=False,
            )
            if response.status_code != 404:
                response.raise_for_status()


@pytest.fixture
def authorized(context, api_token, base_url) -> None:
    """Авторизовать браузерный контекст cookie тестового пользователя."""
    context.add_cookies(
        [
            {
                "name": ACCESS_TOKEN_COOKIE,
                "value": api_token,
                "url": base_url,
            }
        ]
    )


@pytest.fixture(scope="session")
def base_url() -> str:
    return BASE_URL


@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {
        **browser_context_args,
        "base_url": BASE_URL,
        "viewport": {"width": 1280, "height": 720},
    }


@pytest.fixture(autouse=True)
def attach_artifacts(page, context, output_path):
    yield
    allure.attach(page.screenshot(), "Скриншот", allure.attachment_type.PNG)
    context.close()
    if video := page.video:
        video_path = os.path.join(output_path, "video.webm")
        video.save_as(video_path)
        allure.attach.file(video_path, "Видео", allure.attachment_type.WEBM)


def _flow_query(authorization_url: str) -> str:
    parsed = urlsplit(authorization_url)
    return "next=" + quote(
        f"{parsed.path}?{parsed.query}",
        safe="",
    )


def _flow_step(
    client: Client,
    flow_url: str,
    query: str,
    body: dict[str, object] | None = None,
) -> dict[str, object]:
    headers = {"Accept": "application/json"}
    params = {"query": query}
    method = "GET" if body is None else "POST"
    request_kwargs: dict[str, object] = {
        "params": params,
        "headers": headers,
        "follow_redirects": True,
        "raise_for_status": False,
    }
    if body is not None:
        request_kwargs["json"] = body

    response = client.request(method, flow_url, **request_kwargs)
    data = response.json()
    return data


def _start_registration_flow(client: Client) -> tuple[str, str]:
    auth_api = AuthApi(client)
    authorization_url = auth_api.get_api_v1_auth_authorize_url().root[
        "authorization_url"
    ]
    query = _flow_query(authorization_url)
    flow_url = (
        f"{AUTHENTIK_URL.rstrip('/')}/api/v3/flows/executor/{REGISTRATION_FLOW_SLUG}/"
    )
    return flow_url, query


def _complete_authorization(client: Client, redirect_to: str) -> str:
    authorize_url = urljoin(f"{AUTHENTIK_URL.rstrip('/')}/", redirect_to)
    authorize_response = client.request(
        "GET",
        authorize_url,
        follow_redirects=False,
        raise_for_status=False,
    )
    callback_location = authorize_response.headers.get("location")
    callback_url = urljoin(authorize_url, callback_location)
    client.request(
        "GET",
        callback_url,
        follow_redirects=False,
        raise_for_status=False,
    )

    token = client.cookies.get(ACCESS_TOKEN_COOKIE)
    if token is None:
        raise RuntimeError("Authentik не выдал access token после авторизации")
    return token


def _create_test_user() -> tuple[str, str]:
    username = (
        f"autotest_{_en('person.username', mask='l_d')}_"
        f"{_en('cryptographic.token_hex', entropy=4)}"
    )
    password = _en("person.password", length=24)
    configuration = Configuration(
        base_url=API_BASE_URL,
        disable_log=True,
        timeout=30.0,
    )

    with Client(configuration=configuration) as client:
        flow_url, query = _start_registration_flow(client)

        challenge = _flow_step(client, flow_url, query)
        if challenge.get("component") != "ak-stage-prompt":
            raise RuntimeError(
                "Authentik не запросил данные для регистрации тестового "
                f"пользователя: {challenge.get('component')}"
            )

        challenge = _flow_step(
            client,
            flow_url,
            query,
            {
                "component": "ak-stage-prompt",
                "username": username,
                "password": password,
            },
        )

        redirect_to = challenge.get("to")
        if not isinstance(redirect_to, str):
            raise RuntimeError(
                f"Authentik не вернул redirect после регистрации: {challenge}"
            )
        return username, _complete_authorization(client, redirect_to)


def _delete_authentik_user(username: str) -> None:
    if not AUTHENTIK_TOKEN:
        # Secrets expand to an empty string when missing (e.g. in CI),
        # and a user cleanup token is optional - skip instead of sending
        # an illegal "Bearer " header.
        return
    configuration = Configuration(
        base_url=AUTHENTIK_URL,
        disable_log=True,
        timeout=30.0,
        headers={"Authorization": f"Bearer {AUTHENTIK_TOKEN}"},
    )
    with Client(configuration=configuration) as client:
        lookup = client.request(
            "GET",
            "/api/v3/core/users/",
            params={"username": username},
            raise_for_status=False,
        )

        results = lookup.json().get("results", [])
        user_data = next(
            (item for item in results if item.get("username") == username),
            None,
        )
        if user_data is None:
            return

        client.request(
            "DELETE",
            f"/api/v3/core/users/{user_data['pk']}/",
            raise_for_status=False,
        )
