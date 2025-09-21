from selenium.webdriver.common.by import By


class InputElement:
    def __call__(self, autocomplete):
        return By.CSS_SELECTOR, f"some_selector{autocomplete}"


class ButtonElement:
    def __call__(self, button_text):
        return By.CSS_SELECTOR, f"some_selector{button_text}"


class Web:
    input_element = InputElement()
    button_element = ButtonElement()


class Elements:
    web = Web()
