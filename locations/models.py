from django.db import models


class State(models.Model):
    """Represents an Indian State or Union Territory."""
    STATE_TYPE_CHOICES = [
        ('STATE', 'State'),
        ('UT', 'Union Territory'),
    ]

    code = models.CharField(max_length=10, unique=True, db_index=True, help_text="State ISO/Official code e.g. WB, MH, DL")
    name = models.CharField(max_length=100, unique=True, db_index=True)
    state_type = models.CharField(max_length=10, choices=STATE_TYPE_CHOICES, default='STATE')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'State / UT'
        verbose_name_plural = 'States / UTs'

    def __str__(self):
        return f"{self.name} ({self.code})"


class District(models.Model):
    """Represents an administrative District within a State."""
    state = models.ForeignKey(State, on_delete=models.CASCADE, related_name='districts')
    code = models.CharField(max_length=20, unique=True, db_index=True, help_text="District code e.g. WB-KOL")
    name = models.CharField(max_length=100, db_index=True)
    hq_name = models.CharField(max_length=100, blank=True, help_text="Headquarters City/Town")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ('state', 'name')
        verbose_name = 'District'
        verbose_name_plural = 'Districts'

    def __str__(self):
        return f"{self.name}, {self.state.code}"


class Block(models.Model):
    """Represents a Block / ICDS Project under a District."""
    district = models.ForeignKey(District, on_delete=models.CASCADE, related_name='blocks')
    code = models.CharField(max_length=30, unique=True, db_index=True, help_text="Block/Project code e.g. WB-KOL-BLK1")
    name = models.CharField(max_length=100, db_index=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ('district', 'name')
        verbose_name = 'Block / Project'
        verbose_name_plural = 'Blocks / Projects'

    def __str__(self):
        return f"{self.name} ({self.district.name})"


class Sector(models.Model):
    """Represents a Sector within an ICDS Block/Project."""
    block = models.ForeignKey(Block, on_delete=models.CASCADE, related_name='sectors')
    code = models.CharField(max_length=40, unique=True, db_index=True, help_text="Sector code e.g. WB-KOL-BLK1-SEC1")
    name = models.CharField(max_length=100, db_index=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        unique_together = ('block', 'name')
        verbose_name = 'Sector'
        verbose_name_plural = 'Sectors'

    def __str__(self):
        return f"{self.name} - {self.block.name}"
