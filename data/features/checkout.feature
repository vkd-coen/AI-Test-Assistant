Feature: Online checkout
  As a customer
  I want to buy products from the store
  So that I receive my order

  Background:
    Given I am logged in as the standard user

  Scenario: Complete a purchase
    When I add "Sauce Labs Backpack" to the cart
    And I check out with first name "Vik", last name "Tester" and postal code "H3G 1M8"
    And I finish the order
    Then I see the confirmation "Thank you for your order!"

  Scenario Outline: Required customer information
    When I add "Sauce Labs Backpack" to the cart
    And I check out with first name "<first>", last name "<last>" and postal code "<postal>"
    Then I see the checkout error "<error>"

    Examples:
      | first | last   | postal  | error                          |
      |       | Tester | H3G 1M8 | Error: First Name is required  |
      | Vik   |        | H3G 1M8 | Error: Last Name is required   |
      | Vik   | Tester |         | Error: Postal Code is required |

  Scenario: Cart badge counts the products added
    When I add "Sauce Labs Backpack" to the cart
    And I add "Sauce Labs Bike Light" to the cart
    Then the cart badge shows 2
