from datetime import datetime, timedelta


class SubscriptionService:

    def __init__(self, repository, payment_gateway, email_service):
        self.repository = repository
        self.payment_gateway = payment_gateway
        self.email_service = email_service

    def subscribe(self, user_id, plan):

        existing = self.repository.find_by_user_id(user_id)

        if existing:
            raise Exception("Subscription already exists")

        if plan not in ["free", "basic", "premium"]:
            raise Exception("Invalid plan")

        if plan != "free":
            payment_success = self.payment_gateway.charge(user_id, plan)

            if not payment_success:
                raise Exception("Payment failed")

        subscription = {
            "user_id": user_id,
            "plan": plan,
            "status": "active",
            "start_date": datetime.now(),
            "end_date": datetime.now() + timedelta(days=30)
        }

        self.repository.save(subscription)

        self.email_service.send_confirmation(user_id)

        return subscription

    def upgrade(self, user_id, new_plan):

        subscription = self.repository.find_by_user_id(user_id)

        if not subscription:
            raise Exception("Subscription not found")

        plans = ["free", "basic", "premium"]

        current_index = plans.index(subscription["plan"])
        new_index = plans.index(new_plan)

        if new_index < current_index:
            raise Exception("Downgrade is not allowed")

        if new_index == current_index:
            raise Exception("Same plan")

        payment_success = self.payment_gateway.charge(user_id, new_plan)

        if not payment_success:
            raise Exception("Payment failed")

        subscription["plan"] = new_plan

        self.repository.update(subscription)

        return subscription

    def cancel(self, user_id):

        subscription = self.repository.find_by_user_id(user_id)

        if not subscription:
            raise Exception("Subscription not found")

        subscription["status"] = "cancelled"

        self.repository.update(subscription)

        self.email_service.send_confirmation(user_id)

        return subscription

    def is_feature_allowed(self, user_id, feature):

        subscription = self.repository.find_by_user_id(user_id)

        if not subscription:
            return False

        if subscription["status"] == "cancelled":
            return False

        features = {
            "free": ["basic_support"],
            "basic": ["basic_support", "analytics"],
            "premium": [
                "basic_support",
                "analytics",
                "priority_support"
            ]
        }

        return feature in features[subscription["plan"]]

    def get_remaining_days(self, user_id):

        subscription = self.repository.find_by_user_id(user_id)

        if not subscription:
            raise Exception("Subscription not found")

        if subscription["status"] == "cancelled":
            return 0

        remaining = (
            subscription["end_date"] - datetime.now()
        ).days

        return max(remaining, 0)
