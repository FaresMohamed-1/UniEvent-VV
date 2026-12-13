Feature: Ticket check-in
  As the organizer of an event
  I want to check in a ticket at the door
  So that each ticket lets one person in once

  Background:
    Given a confirmed booking with one ticket for "Future Tech Summit"

  Scenario: A valid ticket is accepted once
    Given the organizer of the event is logged in
    When they check the ticket
    Then they see "Ticket accepted"
    And the ticket status is "Used"

  Scenario: The same ticket is refused the second time
    Given the organizer of the event is logged in
    And the ticket has already been checked in
    When they check the ticket
    Then they see "Ticket already used"
    And the ticket status is "Used"

  Scenario: A cancelled ticket is refused
    Given the organizer of the event is logged in
    And the ticket is cancelled
    When they check the ticket
    Then they see "Ticket cancelled"
    And the ticket status is "Cancelled"

  Scenario: An unknown code is refused
    Given the organizer of the event is logged in
    When they check the code "NOSUCHCODE"
    Then they see "Invalid ticket"
    And the ticket status is "Valid"

  Scenario Outline: Only the event's organizer can check a ticket
    Given <user> is logged in
    When they check the ticket
    Then they see "Access denied"
    And the ticket status is "Valid"

    Examples:
      | user              |
      | a student         |
      | an admin          |
      | another organizer |
