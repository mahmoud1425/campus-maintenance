Feature: Assign a ticket to a technician
  As an admin I want to assign a ticket to one technician so that someone owns the fix.

  Scenario: Admin assigns an open ticket
    Given an open ticket "Broken light" exists
    And I am logged in as "admin"
    When I assign ticket "Broken light" to "tech_ali"
    Then ticket "Broken light" has status "Assigned"
    And ticket "Broken light" is assigned to "tech_ali"

  Scenario: An already assigned ticket cannot be assigned again
    Given a ticket "Leaking tap" is assigned to "tech_ali" with status "Assigned"
    And I am logged in as "admin"
    When I assign ticket "Leaking tap" to "tech_mona"
    Then I see the message "Only Open tickets can be assigned"
    And ticket "Leaking tap" is assigned to "tech_ali"
