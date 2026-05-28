import re

from playwright.sync_api import FrameLocator, Locator, Page, expect


def get_app_frame(page: Page) -> FrameLocator:
    return page.frame_locator('iframe[title="Application Container"]').frame_locator(
        'iframe[title="GenericCRM Application"]'
    )


def open_application(page: Page, base_url: str) -> FrameLocator:
    page.goto(base_url)
    page.get_by_role("button", name="Got it").click()

    outer_frame = page.frame_locator('iframe[title="Application Container"]')
    expect(outer_frame.locator("#spinnerOverlay")).to_have_class(re.compile(r"\bhidden\b"))

    return get_app_frame(page)


def navigate_to_data_issues(page: Page, base_url: str) -> FrameLocator:
    app = open_application(page, base_url)
    app.get_by_role("button", name=re.compile(r"Review\s*&\s*Fix Issues")).click()

    data_issues_region = app.get_by_role("region", name="Data Issues")
    expect(data_issues_region).to_be_visible()
    expect(get_issue_cards(app)).to_have_count(10, timeout=10_000)

    return app


def get_issue_cards(app: FrameLocator) -> Locator:
    return app.get_by_role("list", name="Data issue records").get_by_role("listitem")


def get_issue_card_by_sfid(app: FrameLocator, sfid: str) -> Locator:
    return app.locator(f'.issue-card[data-record-id="{sfid}"]')


def get_header_text(header_cell: Locator) -> str:
    first_span = header_cell.locator("span").first

    if first_span.count() > 0:
        return first_span.inner_text().strip()

    return header_cell.inner_text().strip()


def extract_original_row_data(card: Locator) -> dict[str, str]:
    header_cells = card.locator("thead th")
    original_cells = card.locator('tr[data-row-type="original"] td')
    headers = [
        get_header_text(header_cells.nth(index))
        for index in range(header_cells.count())
    ]
    values = [
        original_cells.nth(index).inner_text().strip()
        for index in range(original_cells.count())
    ]

    return {
        header.lower(): value
        for header, value in zip(headers[1:], values[1:])
        if header
    }


def get_original_issue_value(card: Locator) -> str:
    radio = card.get_by_label(re.compile(r"^Select original value:"))
    label = radio.get_attribute("aria-label")

    assert label is not None
    return label.removeprefix("Select original value:").strip()


def get_final_issue_value(card: Locator) -> Locator:
    return card.locator('tr[data-row-type="final"] .cell-editable span')


def select_original_issue_value(card: Locator) -> str:
    original_value = get_original_issue_value(card)
    card.get_by_label(re.compile(r"^Select original value:")).check()
    expect(get_final_issue_value(card)).to_have_text(original_value)

    return original_value


def edit_final_issue_value(card: Locator, value: str) -> None:
    editable_cell = card.locator('tr[data-row-type="final"] .cell-editable')
    editable_cell.click()

    input_field = editable_cell.locator("input.inline-edit-input")
    expect(input_field).to_be_visible()
    input_field.fill(value)
    input_field.press("Enter")

    expect(get_final_issue_value(card)).to_have_text(value)


def test_navigate_to_data_issues_grid(page: Page, base_url: str) -> None:
    app = navigate_to_data_issues(page, base_url)

    expect(get_issue_cards(app)).to_have_count(10)


def test_original_rows_have_non_empty_sfid(page: Page, base_url: str) -> None:
    app = navigate_to_data_issues(page, base_url)
    cards = get_issue_cards(app)
    extracted_sfids: list[str] = []

    for index in range(cards.count()):
        row_data = extract_original_row_data(cards.nth(index))
        sfid = row_data["sfid"].strip()

        assert sfid, f"Original row for card {index + 1} has an empty sfid"
        extracted_sfids.append(sfid)

    assert len(extracted_sfids) == 10


def test_select_original_value_for_seventh_issue_updates_final_row(
    page: Page, base_url: str
) -> None:
    app = navigate_to_data_issues(page, base_url)
    seventh_card = get_issue_cards(app).nth(6)

    original_value = select_original_issue_value(seventh_card)

    expect(get_final_issue_value(seventh_card)).to_have_text(original_value)


def test_edit_final_row_issue_value_by_sfid(page: Page, base_url: str) -> None:
    app = navigate_to_data_issues(page, base_url)
    card = get_issue_card_by_sfid(app, "00Qak00000RHtuzEAD")

    edit_final_issue_value(card, "123 Test Street")

    expect(get_final_issue_value(card)).to_have_text("123 Test Street")


def test_checkbox_selection_counter(page: Page, base_url: str) -> None:
    app = navigate_to_data_issues(page, base_url)
    cards = get_issue_cards(app)
    counter = app.locator("#confirmBar")

    cards.nth(0).get_by_role("checkbox").check()
    cards.nth(2).get_by_role("checkbox").check()
    cards.nth(4).get_by_role("checkbox").check()
    expect(counter).to_contain_text("3 issue(s) selected")

    app.get_by_label("Select all issues").check()
    expect(counter).to_contain_text("10 issue(s) selected")

    app.get_by_label("Select all issues").uncheck()
    expect(counter).not_to_be_visible()
