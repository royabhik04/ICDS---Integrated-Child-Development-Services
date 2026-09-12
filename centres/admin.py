from django.contrib import admin
from .models import AnganwadiCentre


@admin.register(AnganwadiCentre)
class AnganwadiCentreAdmin(admin.ModelAdmin):
    list_display = (
        'centre_code', 'name', 'get_sector', 'get_block', 'get_district',
        'building_status', 'capacity', 'water_available', 'electricity_available',
        'toilet_available', 'kitchen_available', 'status'
    )
    list_filter = (
        'status', 'building_status', 'water_available', 'electricity_available',
        'toilet_available', 'kitchen_available', 'sector__block__district'
    )
    search_fields = ('centre_code', 'name', 'address', 'contact_number')
    ordering = ('centre_code',)

    fieldsets = (
        ('Basic Information', {
            'fields': ('sector', 'centre_code', 'name', 'address', 'pincode', 'contact_number', 'operational_since', 'status')
        }),
        ('GIS Coordinates', {
            'description': 'Geographic latitude and longitude for GIS mapping and routing.',
            'fields': ('latitude', 'longitude')
        }),
        ('Infrastructure & Amenities', {
            'fields': (
                'building_status', 'capacity', 'water_available', 'electricity_available',
                'toilet_available', 'kitchen_available', 'weighing_scale_available',
                'infantometer_available'
            )
        }),
    )

    @admin.display(description='Sector')
    def get_sector(self, obj):
        return obj.sector.name

    @admin.display(description='Block')
    def get_block(self, obj):
        return obj.sector.block.name

    @admin.display(description='District')
    def get_district(self, obj):
        return obj.sector.block.district.name
