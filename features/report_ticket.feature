Feature: Report a maintenance problem
  As a student I want to report a broken facility so that it gets fixed.

  Scenario: A reporter submits a valid ticket
    Given I am logged in as "sara"
    When I report a ticket titled "Broken light" in category "Electrical" at location "Hall B"
    Then I see the message "Ticket created."
    And my ticket list shows "Broken light"

  Scenario Outline: A reporter submits invalid data
    Given I am logged in as "sara"
    When I report a ticket titled "<title>" in category "<category>" at location "<location>"
    Then I see the message "<message>"

    Examples:
      | title        | category   | location | message                              |
      | Hi           | Plumbing   | Library  | Title must be at least 5 characters. |
      | Leaking tap  | Plumbing   | X        | Location is required.                |
      | Leaking tap  | Magic      | Library  | Please choose a valid category.      |
