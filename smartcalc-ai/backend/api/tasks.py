from celery import shared_task
from django.contrib.auth.models import User
from api.models import CalculationHistory, UserActivity
import logging

logger = logging.getLogger(__name__)

@shared_task
def log_calculation_task(user_id, expression, result, mode, raw_input=None, sentiment=None):
    """Log calculation events asynchronously into the database."""
    try:
        user = User.objects.get(id=user_id)
        CalculationHistory.objects.create(
            user=user,
            expression=expression,
            result=result,
            mode=mode,
            raw_input=raw_input,
            sentiment=sentiment
        )
        logger.info(f"Asynchronously logged calculation: {expression} = {result} for user {user.username}")
        return True
    except User.DoesNotExist:
        logger.error(f"Failed to log calculation: User with ID {user_id} does not exist.")
        return False
    except Exception as e:
        logger.error(f"Error logging calculation: {e}")
        return False

@shared_task
def log_activity_task(user_id, activity_type, details=None):
    """Log user activity metrics asynchronously."""
    try:
        user = User.objects.get(id=user_id)
        UserActivity.objects.create(
            user=user,
            activity_type=activity_type,
            details=details
        )
        logger.info(f"Asynchronously logged user activity '{activity_type}' for {user.username}")
        return True
    except User.DoesNotExist:
        logger.error(f"Failed to log activity: User with ID {user_id} does not exist.")
        return False
    except Exception as e:
        logger.error(f"Error logging activity: {e}")
        return False

@shared_task
def send_password_reset_email_task(email, reset_link):
    """Mock background email sending for password resets."""
    logger.info(f"Mock email triggered: Sent password reset link {reset_link} to {email}")
    return True
