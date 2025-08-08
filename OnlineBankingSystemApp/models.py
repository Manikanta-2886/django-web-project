import uuid
from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    mobile = models.CharField(max_length=15)
    address = models.TextField()
    default_id = models.CharField(max_length=10, unique=True, blank=True)
    pin = models.CharField(max_length=6, blank=True, null=True)
    balance = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    profile_photo = models.ImageField(upload_to='profiles/', default='profiles/default.jpg')
    is_admin = models.BooleanField(default=False)

    def save(self, *args, **kwargs):
        if not self.default_id:
            self.default_id = str(uuid.uuid4())[:10].upper()
            self.balance = 20000.00  # Credit ₹20,000 on first account creation
        super().save(*args, **kwargs)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Contact(models.Model):
    name = models.CharField(max_length=100)
    email = models.EmailField()
    message = models.TextField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Message from {self.name} ({self.email})"


class Transaction(models.Model):
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_transactions')
    receiver = models.ForeignKey(User, on_delete=models.CASCADE, related_name='received_transactions')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    timestamp = models.DateTimeField(auto_now_add=True)
    note = models.CharField(max_length=255, blank=True, null=True)

    def __str__(self):
        return f"{self.sender.username} → {self.receiver.username} : ₹{self.amount}"
