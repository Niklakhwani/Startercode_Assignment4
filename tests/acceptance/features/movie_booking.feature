@acceptance
Feature: Movie ticket booking
  As a movie-goer
  I want to book tickets for a movie
  So that I have a guaranteed seat at the screening

  Business rules:
    1. Customers must be at least 13 years old to book tickets.
    2. Ticket quantity must be greater than zero.
    3. Customers cannot book more tickets than available seats.
    4. Successful bookings reduce the available seat count.
    5. Sold-out movies cannot accept additional bookings.

  # ---------------------------------------------------------------- success

  @success @rule4
  Scenario: Successful booking reduces the available seats
    Given a movie "The Batman" has 20 available seats
    And a customer "John" is 25 years old
    When the customer books 2 tickets
    Then the booking is successful
    And 18 seats remain available

  @success @rule1
  Scenario: A customer who is exactly 13 years old can book
    Given a movie "Inside Out 2" has 10 available seats
    And a customer "Maya" is 13 years old
    When the customer books 1 ticket
    Then the booking is successful
    And 9 seats remain available

  @success @rule3 @rule4
  Scenario: Booking every remaining seat sells out the movie
    Given a movie "Dune" has 5 available seats
    And a customer "Sara" is 30 years old
    When the customer books 5 tickets
    Then the booking is successful
    And 0 seats remain available

  @success @rule4
  Scenario: Consecutive bookings keep reducing the available seats
    Given a movie "Oppenheimer" has 20 available seats
    And a customer "Liam" is 40 years old
    When the customer books 5 tickets
    And the customer books 3 tickets
    Then the booking is successful
    And 12 seats remain available

  # ---------------------------------------------------------------- failure

  @failure @rule1
  Scenario: Customer under 13 cannot book tickets
    Given a movie "The Batman" has 20 available seats
    And a customer "Tim" is 12 years old
    When the customer books 1 ticket
    Then the booking is rejected because the customer is under the minimum age
    And 20 seats remain available

  @failure @rule2
  Scenario Outline: Ticket quantity must be greater than zero
    Given a movie "The Batman" has 20 available seats
    And a customer "John" is 25 years old
    When the customer books <quantity> tickets
    Then the booking is rejected because the ticket quantity is invalid
    And 20 seats remain available

    Examples:
      | quantity |
      | 0        |
      | -3       |

  @failure @rule3
  Scenario: Customer cannot book more tickets than the available seats
    Given a movie "Dune" has 5 available seats
    And a customer "Sara" is 30 years old
    When the customer books 6 tickets
    Then the booking is rejected because there are not enough seats available
    And 5 seats remain available

  @failure @rule5
  Scenario: A sold-out movie cannot accept additional bookings
    Given a movie "Interstellar" is sold out
    And a customer "Ava" is 22 years old
    When the customer books 1 ticket
    Then the booking is rejected because the movie is sold out
    And 0 seats remain available
