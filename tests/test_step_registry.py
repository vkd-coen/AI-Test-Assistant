from ai_test_gen.step_registry import expression_to_regex, load_step_definitions

STEPS_FILE = "data/step_definitions/checkout.steps.ts"


def test_loads_all_seven_step_definitions():
    steps = load_step_definitions(STEPS_FILE)
    assert len(steps) == 7
    assert steps[0].keyword == "Given"
    assert steps[0].pattern == "I am logged in as the standard user"


def test_multiline_definition_is_found():
    patterns = [s.pattern for s in load_step_definitions(STEPS_FILE)]
    assert "I check out with first name {string}, last name {string} and postal code {string}" in patterns


def test_string_parameter_matches_quoted_text_only():
    regex = expression_to_regex("I add {string} to the cart")
    assert regex.fullmatch('I add "Sauce Labs Backpack" to the cart')
    assert not regex.fullmatch("I add Sauce Labs Backpack to the cart")


def test_int_parameter_matches_numbers_and_placeholders():
    regex = expression_to_regex("the cart badge shows {int}")
    assert regex.fullmatch("the cart badge shows 2")
    assert regex.fullmatch("the cart badge shows <count>")
    assert not regex.fullmatch("the cart badge shows two")
