from django.db import models

# Create your models here.
class State(models.Model):
    name = models.CharField(max_length=100, unique=True,blank=True,null=True)
    description = models.TextField(blank=True,null=True)

    class Meta:
        verbose_name_plural = "States"
        ordering = ['name']

    def __str__(self):
        return self.name


class City(models.Model):
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='cities',blank=True,null=True)
    name = models.CharField(max_length=100,blank=True,null=True)
    description = models.TextField(blank=True,null=True)

    class Meta:
        unique_together = ('state', 'name')
        verbose_name_plural = "Cities"
        ordering = ['name']

    def __str__(self):
        return f"{self.name}, {self.state.name}"


class LegalArea(models.Model):
    name = models.CharField(max_length=100, unique=True,blank=True,null=True)
    description = models.TextField(blank=True,null=True)

    def __str__(self):
        return self.name
