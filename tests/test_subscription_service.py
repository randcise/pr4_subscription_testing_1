from unittest.mock import Mock
from datetime import datetime, timedelta
import pytest

from services.subscription_service import SubscriptionService


class TestSubscriptionService:

    def setup_method(self):

        # Arrange
        self.repository = Mock()
        self.payment_gateway = Mock()
        self.email_service = Mock()

        self.service = SubscriptionService(
            self.repository,
            self.payment_gateway,
            self.email_service
        )

    # ==================================================
    # SUBSCRIBE TESTS
    # ==================================================

    def test_subscribe_premium_success(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None
        self.payment_gateway.charge.return_value = True

        # Act
        result = self.service.subscribe(1, "premium")

        # Assert
        assert result["plan"] == "premium"

    def test_subscribe_basic_success(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None
        self.payment_gateway.charge.return_value = True

        # Act
        result = self.service.subscribe(1, "basic")

        # Assert
        assert result["plan"] == "basic"

    def test_subscribe_free_success(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None

        # Act
        result = self.service.subscribe(1, "free")

        # Assert
        assert result["plan"] == "free"

    def test_subscribe_existing_subscription(self):

        # Arrange
        self.repository.find_by_user_id.return_value = {
            "user_id": 1
        }

        # Act / Assert
        with pytest.raises(Exception):
            self.service.subscribe(1, "premium")

    def test_subscribe_invalid_plan(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None

        # Act / Assert
        with pytest.raises(Exception):
            self.service.subscribe(1, "vip")

    def test_subscribe_payment_failed(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None
        self.payment_gateway.charge.return_value = False

        # Act / Assert
        with pytest.raises(Exception):
            self.service.subscribe(1, "premium")

    def test_subscribe_calls_email_service(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None
        self.payment_gateway.charge.return_value = True

        # Act
        self.service.subscribe(1, "premium")

        # Assert
        self.email_service.send_confirmation.assert_called_once()

    # ==================================================
    # UPGRADE TESTS
    # ==================================================

    def test_upgrade_basic_to_premium(self):

        # Arrange
        subscription = {
            "plan": "basic"
        }

        self.repository.find_by_user_id.return_value = subscription
        self.payment_gateway.charge.return_value = True

        # Act
        result = self.service.upgrade(1, "premium")

        # Assert
        assert result["plan"] == "premium"

    def test_upgrade_free_to_basic(self):

        # Arrange
        subscription = {
            "plan": "free"
        }

        self.repository.find_by_user_id.return_value = subscription
        self.payment_gateway.charge.return_value = True

        # Act
        result = self.service.upgrade(1, "basic")

        # Assert
        assert result["plan"] == "basic"

    def test_upgrade_same_plan(self):

        # Arrange
        subscription = {
            "plan": "basic"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act / Assert
        with pytest.raises(Exception):
            self.service.upgrade(1, "basic")

    def test_upgrade_downgrade_not_allowed(self):

        # Arrange
        subscription = {
            "plan": "premium"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act / Assert
        with pytest.raises(Exception):
            self.service.upgrade(1, "basic")

    def test_upgrade_subscription_not_found(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None

        # Act / Assert
        with pytest.raises(Exception):
            self.service.upgrade(1, "premium")

    def test_upgrade_payment_failed(self):

        # Arrange
        subscription = {
            "plan": "basic"
        }

        self.repository.find_by_user_id.return_value = subscription
        self.payment_gateway.charge.return_value = False

        # Act / Assert
        with pytest.raises(Exception):
            self.service.upgrade(1, "premium")

    # ==================================================
    # CANCEL TESTS
    # ==================================================

    def test_cancel_success(self):

        # Arrange
        subscription = {
            "status": "active"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.cancel(1)

        # Assert
        assert result["status"] == "cancelled"

    def test_cancel_subscription_not_found(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None

        # Act / Assert
        with pytest.raises(Exception):
            self.service.cancel(1)

    def test_cancel_calls_email_service(self):

        # Arrange
        subscription = {
            "status": "active"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        self.service.cancel(1)

        # Assert
        self.email_service.send_confirmation.assert_called_once()

    # ==================================================
    # FEATURE ACCESS TESTS
    # ==================================================

    def test_feature_allowed_for_premium(self):

        # Arrange
        subscription = {
            "plan": "premium",
            "status": "active"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.is_feature_allowed(
            1,
            "priority_support"
        )

        # Assert
        assert result is True

    def test_feature_denied_for_free(self):

        # Arrange
        subscription = {
            "plan": "free",
            "status": "active"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.is_feature_allowed(
            1,
            "priority_support"
        )

        # Assert
        assert result is False

    def test_feature_denied_for_cancelled_subscription(self):

        # Arrange
        subscription = {
            "plan": "premium",
            "status": "cancelled"
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.is_feature_allowed(
            1,
            "priority_support"
        )

        # Assert
        assert result is False

    # ==================================================
    # REMAINING DAYS TESTS
    # ==================================================

    def test_remaining_days_success(self):

        # Arrange
        subscription = {
            "status": "active",
            "end_date": datetime.now() + timedelta(days=10)
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.get_remaining_days(1)

        # Assert
        assert result >= 9

    def test_remaining_days_cancelled(self):

        # Arrange
        subscription = {
            "status": "cancelled",
            "end_date": datetime.now()
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.get_remaining_days(1)

        # Assert
        assert result == 0

    def test_remaining_days_expired(self):

        # Arrange
        subscription = {
            "status": "active",
            "end_date": datetime.now() - timedelta(days=5)
        }

        self.repository.find_by_user_id.return_value = subscription

        # Act
        result = self.service.get_remaining_days(1)

        # Assert
        assert result == 0

    def test_remaining_days_not_found(self):

        # Arrange
        self.repository.find_by_user_id.return_value = None

        # Act / Assert
        with pytest.raises(Exception):
            self.service.get_remaining_days(1)