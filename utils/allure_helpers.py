import allure


def attach_screenshot_on_failure(item, report) -> None:
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            try:
                screenshot_bytes = page.screenshot(full_page=True)
                allure.attach(
                    screenshot_bytes,
                    name="screenshot-on-failure",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception as e:
                print(f"Could not capture failure screenshot: {e}")
