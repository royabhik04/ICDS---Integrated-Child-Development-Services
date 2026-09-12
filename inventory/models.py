from django.db import models
from django.utils import timezone
from centres.models import AnganwadiCentre
from accounts.models import User


class InventoryItem(models.Model):
    """Stock item master for an Anganwadi Centre."""

    CATEGORY_CHOICES = [
        ('FOOD_GRAINS', 'Food Grains (Rice, Wheat, Dal, Millets)'),
        ('FORTIFIED_OIL', 'Fortified Cooking Oil'),
        ('THR_MIX', 'Take Home Ration (THR) Packets'),
        ('SUPPLEMENTS_IFA', 'IFA Tablets / Syrups & Supplements'),
        ('MEDICINE_KIT', 'Essential Medicine Kit (ORS, Zinc, Paracetamol)'),
        ('EQUIPMENT', 'Measurement & Anthropometric Equipment'),
        ('STATIONERY', 'Registers, Charts & Learning Materials'),
        ('OTHER', 'Other Supplies'),
    ]

    UNIT_CHOICES = [
        ('KG', 'Kilograms (kg)'),
        ('LITRE', 'Litres (L)'),
        ('PACKETS', 'Packets / Pouches'),
        ('TABLETS', 'Tablets / Strips'),
        ('BOTTLES', 'Bottles'),
        ('UNITS', 'Units / Pieces'),
        ('BOXES', 'Boxes'),
    ]

    STATUS_CHOICES = [
        ('ADEQUATE', 'Adequate Stock'),
        ('LOW_STOCK', 'Low Stock (Reorder Needed)'),
        ('OUT_OF_STOCK', 'Out of Stock (Stock-out Alert)'),
    ]

    centre = models.ForeignKey(AnganwadiCentre, on_delete=models.CASCADE, related_name='inventory_items')
    item_name = models.CharField(max_length=150, db_index=True)
    category = models.CharField(max_length=25, choices=CATEGORY_CHOICES, default='FOOD_GRAINS', db_index=True)
    unit = models.CharField(max_length=15, choices=UNIT_CHOICES, default='KG')
    
    minimum_stock = models.DecimalField(max_digits=10, decimal_places=2, default=10.0, help_text="Threshold for low-stock warning")
    current_stock = models.DecimalField(max_digits=10, decimal_places=2, default=0.0, help_text="Current balance on hand")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='ADEQUATE', db_index=True)
    
    last_restocked_date = models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['item_name']
        unique_together = ('centre', 'item_name')
        verbose_name = 'Inventory Item'
        verbose_name_plural = 'Inventory Items'

    def __str__(self):
        return f"{self.item_name} ({self.centre.name}): {self.current_stock} {self.unit}"

    def update_stock_status(self):
        """Recalculates stock status based on current stock vs minimum stock threshold."""
        if self.current_stock <= 0:
            self.status = 'OUT_OF_STOCK'
        elif self.current_stock <= self.minimum_stock:
            self.status = 'LOW_STOCK'
        else:
            self.status = 'ADEQUATE'
        self.save(update_fields=['status', 'updated_at'])


class StockTransaction(models.Model):
    """Immutable ledger of all stock additions, distributions, and wastage adjustments."""

    TRANSACTION_CHOICES = [
        ('RECEIVED', 'Stock Received (From Sector / Supplier)'),
        ('DISTRIBUTED', 'Distributed (SNP Meals / Beneficiaries)'),
        ('WASTAGE', 'Damaged / Expired / Spoiled'),
        ('ADJUSTMENT', 'Audit Adjustment / Correction'),
    ]

    item = models.ForeignKey(InventoryItem, on_delete=models.CASCADE, related_name='transactions')
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_CHOICES, db_index=True)
    quantity = models.DecimalField(max_digits=10, decimal_places=2, help_text="Quantity transacted")
    opening_stock = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    closing_stock = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    
    transaction_date = models.DateField(default=timezone.localdate, db_index=True)
    source_destination = models.CharField(max_length=150, blank=True, help_text="Supplier invoice # or Beneficiary distribution note")
    batch_number = models.CharField(max_length=50, blank=True)
    expiry_date = models.DateField(null=True, blank=True)
    
    recorded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='stock_transactions')
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-transaction_date', '-id']
        verbose_name = 'Stock Transaction'
        verbose_name_plural = 'Stock Transactions'

    def __str__(self):
        return f"{self.item.item_name} [{self.get_transaction_type_display()}]: {self.quantity} {self.item.unit} on {self.transaction_date}"

    def save(self, *args, **kwargs):
        """Auto-computes closing stock balance and updates parent InventoryItem."""
        if not self.pk:
            item = self.item
            self.opening_stock = item.current_stock
            if self.transaction_type == 'RECEIVED':
                item.current_stock += self.quantity
                item.last_restocked_date = self.transaction_date
            elif self.transaction_type in ['DISTRIBUTED', 'WASTAGE']:
                item.current_stock = max(0, item.current_stock - self.quantity)
            elif self.transaction_type == 'ADJUSTMENT':
                item.current_stock = self.quantity
            self.closing_stock = item.current_stock
            item.update_stock_status()
        super().save(*args, **kwargs)
