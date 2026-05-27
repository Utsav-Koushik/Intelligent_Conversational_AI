from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class UserPreference(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='preference')
    theme = models.CharField(max_length=20, default='dark')
    language = models.CharField(max_length=10, default='en')
    angle_unit = models.CharField(max_length=10, default='rad') # 'rad' or 'deg'
    decimal_places = models.IntegerField(default=4)

    def __str__(self):
        return f"{self.user.username}'s preferences"

class CalculationHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='history', db_index=True)
    expression = models.CharField(max_length=500)
    result = models.CharField(max_length=255)
    mode = models.CharField(max_length=50, default='basic')
    raw_input = models.CharField(max_length=500, blank=True, null=True) # For AI natural text
    sentiment = models.CharField(max_length=50, blank=True, null=True)  # User sentiment payload
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username}: {self.expression} = {self.result} ({self.mode})"

class SavedFormula(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='formulas', db_index=True)
    name = models.CharField(max_length=100)
    formula_expression = models.CharField(max_length=500) # e.g. "x^2 + y^2"
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'name')

    def __str__(self):
        return f"{self.user.username} formula: {self.name}"

class UserActivity(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='activities', db_index=True)
    activity_type = models.CharField(max_length=100) # 'login', 'calculate', 'save_formula'
    details = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.activity_type} - {self.created_at}"

# Signals to automatically create UserPreference when a User is created
@receiver(post_save, sender=User)
def create_user_preferences(sender, instance, created, **kwargs):
    if created:
        UserPreference.objects.create(user=instance)

@receiver(post_save, sender=User)
def save_user_preferences(sender, instance, **kwargs):
    if hasattr(instance, 'preference'):
        instance.preference.save()
