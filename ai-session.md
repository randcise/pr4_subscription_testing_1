Generate a complete Python project for unit testing a SubscriptionService using pytest and unittest.mock.

The project must include:
- SubscriptionService class
- methods: subscribe, upgrade, cancel, is_feature_allowed, get_remaining_days
- mocked dependencies:
  - SubscriptionRepository
  - PaymentGateway
  - EmailService

Requirements:
- minimum 20 unit tests
- use AAA pattern (Arrange / Act / Assert)
- include edge cases:
  - downgrade attempt
  - duplicate subscription
  - cancelling non-existing subscription
  - failed payment
  - invalid plan
- achieve at least 80% code coverage
- use pytest and pytest-cov
- include README.md
- provide full project structure
- all code should be ready to run in VS Code

Use clean and well-structured Python code with comments.
# Project Structure

```text
subscription_project/
│
├── app/
│   ├── __init__.py
│   ├── service.py
│   ├── models.py
│   └── dependencies.py
│
├── tests/
│   ├── __init__.py
│   └── test_subscription_service.py
│
├── requirements.txt
├── pytest.ini
└── README.md
```

---

# app/models.py

```python
from dataclasses import dataclass
from datetime import datetime


@dataclass
class Subscription:
    user_id: int
    plan: str
    start_date: datetime
    active: bool = True
```

---

# app/dependencies.py

```python
class SubscriptionRepository:
    def get_subscription(self, user_id):
        pass

    def save(self, subscription):
        pass

    def delete(self, user_id):
        pass


class PaymentGateway:
    def process_payment(self, user_id, amount):
        pass


class EmailService:
    def send_email(self, user_id, message):
        pass
```

---

# app/service.py

```python
from datetime import datetime, timedelta
from app.models import Subscription


class SubscriptionService:
    VALID_PLANS = {
        "basic": 10,
        "premium": 20,
        "vip": 30
    }

    FEATURES = {
        "basic": ["stream"],
        "premium": ["stream", "download"],
        "vip": ["stream", "download", "offline"]
    }

    def __init__(self, repository, payment_gateway, email_service):
        self.repository = repository
        self.payment_gateway = payment_gateway
        self.email_service = email_service

    def subscribe(self, user_id, plan):
        if plan not in self.VALID_PLANS:
            raise ValueError("Invalid plan")

        existing = self.repository.get_subscription(user_id)

        if existing and existing.active:
            raise ValueError("Subscription already exists")

        payment_success = self.payment_gateway.process_payment(
            user_id,
            self.VALID_PLANS[plan]
        )

        if not payment_success:
            raise RuntimeError("Payment failed")

        subscription = Subscription(
            user_id=user_id,
            plan=plan,
            start_date=datetime.now()
        )

        self.repository.save(subscription)
        self.email_service.send_email(user_id, "Subscription created")

        return subscription

    def upgrade(self, user_id, new_plan):
        subscription = self.repository.get_subscription(user_id)

        if not subscription:
            raise ValueError("Subscription not found")

        plans = list(self.VALID_PLANS.keys())

        if plans.index(new_plan) < plans.index(subscription.plan):
            raise ValueError("Downgrade not allowed")

        subscription.plan = new_plan
        self.repository.save(subscription)

        return subscription

    def cancel(self, user_id):
        subscription = self.repository.get_subscription(user_id)

        if not subscription:
            raise ValueError("Subscription not found")

        subscription.active = False
        self.repository.delete(user_id)

        return True

    def is_feature_allowed(self, user_id, feature):
        subscription = self.repository.get_subscription(user_id)

        if not subscription or not subscription.active:
            return False

        return feature in self.FEATURES[subscription.plan]

    def get_remaining_days(self, user_id):
        subscription = self.repository.get_subscription(user_id)

        if not subscription:
            return 0

        end_date = subscription.start_date + timedelta(days=30)
        remaining = (end_date - datetime.now()).days

        return max(remaining, 0)
```

---

# tests/test_subscription_service.py

```python
import pytest
from unittest.mock import Mock
from datetime import datetime, timedelta

from app.service import SubscriptionService
from app.models import Subscription


@pytest.fixture
def mocks():
    repository = Mock()
    payment = Mock()
    email = Mock()

    service = SubscriptionService(repository, payment, email)

    return service, repository, payment, email


def create_subscription(plan="basic", active=True):
    return Subscription(
        user_id=1,
        plan=plan,
        start_date=datetime.now() - timedelta(days=5),
        active=active
    )


# 1
def test_subscribe_success(mocks):
    service, repo, payment, email = mocks

    repo.get_subscription.return_value = None
    payment.process_payment.return_value = True

    result = service.subscribe(1, "basic")

    assert result.plan == "basic"


# 2
def test_invalid_plan(mocks):
    service, _, _, _ = mocks

    with pytest.raises(ValueError):
        service.subscribe(1, "gold")


# 3
def test_duplicate_subscription(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription()

    with pytest.raises(ValueError):
        service.subscribe(1, "basic")


# 4
def test_failed_payment(mocks):
    service, repo, payment, _ = mocks

    repo.get_subscription.return_value = None
    payment.process_payment.return_value = False

    with pytest.raises(RuntimeError):
        service.subscribe(1, "basic")


# 5
def test_upgrade_success(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription("basic")

    result = service.upgrade(1, "premium")

    assert result.plan == "premium"


# 6
def test_downgrade_attempt(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription("vip")

    with pytest.raises(ValueError):
        service.upgrade(1, "basic")


# 7
def test_upgrade_missing_subscription(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = None

    with pytest.raises(ValueError):
        service.upgrade(1, "premium")


# 8
def test_cancel_success(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription()

    result = service.cancel(1)

    assert result is True


# 9
def test_cancel_non_existing(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = None

    with pytest.raises(ValueError):
        service.cancel(1)


# 10
def test_feature_allowed(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription("premium")

    assert service.is_feature_allowed(1, "download") is True


# 11
def test_feature_not_allowed(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription("basic")

    assert service.is_feature_allowed(1, "offline") is False


# 12
def test_feature_no_subscription(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = None

    assert service.is_feature_allowed(1, "stream") is False


# 13
def test_feature_inactive_subscription(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription(active=False)

    assert service.is_feature_allowed(1, "stream") is False


# 14
def test_remaining_days_positive(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription()

    assert service.get_remaining_days(1) > 0


# 15
def test_remaining_days_no_subscription(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = None

    assert service.get_remaining_days(1) == 0


# 16
def test_email_sent(mocks):
    service, repo, payment, email = mocks

    repo.get_subscription.return_value = None
    payment.process_payment.return_value = True

    service.subscribe(1, "basic")

    email.send_email.assert_called_once()


# 17
def test_repository_save_called(mocks):
    service, repo, payment, _ = mocks

    repo.get_subscription.return_value = None
    payment.process_payment.return_value = True

    service.subscribe(1, "basic")

    repo.save.assert_called_once()


# 18
def test_repository_delete_called(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription()

    service.cancel(1)

    repo.delete.assert_called_once()


# 19
def test_upgrade_save_called(mocks):
    service, repo, _, _ = mocks

    repo.get_subscription.return_value = create_subscription()

    service.upgrade(1, "premium")

    repo.save.assert_called()


# 20
def test_remaining_days_expired(mocks):
    service, repo, _, _ = mocks

    sub = Subscription(
        user_id=1,
        plan="basic",
        start_date=datetime.now() - timedelta(days=40)
    )

    repo.get_subscription.return_value = sub

    assert service.get_remaining_days(1) == 0
```

---

# requirements.txt

```text
pytest
pytest-cov
```

---

# pytest.ini

```ini
[pytest]
python_files = test_*.py
```

---

# README.md

````markdown
# Subscription Service Testing Project

## Installation

```bash
pip install -r requirements.txt
````

## Run Tests

```bash
pytest
```

## Run Tests With Coverage

```bash
pytest --cov=app
```

## Features

* Subscription creation
* Upgrade handling
* Cancellation
* Feature access validation
* Remaining subscription days calculation

## Technologies

* Python
* pytest
* unittest.mock
* pytest-cov

```
```
