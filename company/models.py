from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Company(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='company_profile')
    company_name = models.CharField(max_length=255)
    professional_email = models.EmailField()
    
    def __str__(self):
        return self.company_name
