# Practical Work 4 — Unit Testing Subscription Service

## Project Description

This project contains unit tests for the `SubscriptionService` implemented in Python using the `pytest` framework.

The goal of the practical work is:
- testing business logic,
- isolating dependencies using mocks,
- checking edge cases,
- achieving high code coverage.

---

# Technologies Used

- Python 3.13
- pytest
- pytest-cov
- unittest.mock

---

# Project Structure

```txt
pr4_subscription_testing_1/
│
├── services/
│   ├── __init__.py
│   └── subscription_service.py
│
├── tests/
│   ├── __init__.py
│   └── test_subscription_service.py
│
├── ai-session.md
├── README.md
└── requirements.txt
```

---

# Tested Methods

The following methods of `SubscriptionService` are covered by unit tests:

- `subscribe(user_id, plan)`
- `upgrade(user_id, new_plan)`
- `cancel(user_id)`
- `is_feature_allowed(user_id, feature)`
- `get_remaining_days(user_id)`

---

# Mocked Dependencies

The following dependencies are mocked:

- `SubscriptionRepository`
- `PaymentGateway`
- `EmailService`

Mocks are used to isolate unit tests from external systems.

---

# Edge Cases Covered

The tests include validation of edge cases:

- downgrade attempt,
- duplicate subscription,
- cancelling non-existing subscription,
- invalid plan,
- failed payment,
- expired subscription,
- cancelled subscription.

---

# Running Tests

## Install dependencies

```bash
pip install -r requirements.txt
```

## Run all tests

```bash
pytest
```

## Run tests with coverage

```bash
pytest --cov=services
```

---

# Test Results

- Total tests: 23
- Passed tests: 23
- Code coverage: 98%

---

# Testing Pattern

All tests follow the AAA pattern:

- Arrange
- Act
- Assert

---

# Author

Practical work for unit testing and mocking in Python.
