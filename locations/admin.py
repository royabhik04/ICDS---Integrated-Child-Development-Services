from django.contrib import admin
from .models import State, District, Block, Sector


@admin.register(State)
class StateAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'state_type', 'is_active', 'created_at')
    list_filter = ('state_type', 'is_active')
    search_fields = ('code', 'name')
    ordering = ('name',)


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'state', 'hq_name', 'is_active')
    list_filter = ('state', 'is_active')
    search_fields = ('code', 'name', 'hq_name')
    ordering = ('state__name', 'name')


@admin.register(Block)
class BlockAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'district', 'get_state', 'is_active')
    list_filter = ('district__state', 'district', 'is_active')
    search_fields = ('code', 'name')
    ordering = ('district__name', 'name')

    @admin.display(description='State')
    def get_state(self, obj):
        return obj.district.state.name


@admin.register(Sector)
class SectorAdmin(admin.ModelAdmin):
    list_display = ('code', 'name', 'block', 'get_district', 'is_active')
    list_filter = ('block__district__state', 'block__district', 'is_active')
    search_fields = ('code', 'name')
    ordering = ('block__name', 'name')

    @admin.display(description='District')
    def get_district(self, obj):
        return obj.block.district.name
