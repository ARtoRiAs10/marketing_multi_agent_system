Feature: Adaptive marketing campaign
  As a marketer
  I want agents that learn from past campaigns
  So that budget follows proven channel performance

  Scenario: Memory shifts future allocation
    Given a memory where email ROI beat search ROI
    When I allocate a budget with equal research scores
    Then email receives more than its cold-start share

  Scenario: Campaign sums to budget
    Given a product brief and a 10000 budget
    When the orchestrator runs a campaign
    Then allocations sum to 10000
    And copy exists for every funded channel
