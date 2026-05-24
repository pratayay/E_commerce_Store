from django.contrib import admin
from import_export.admin import ImportExportModelAdmin
from django.db.models import Count
from django.utils.html import format_html
from .models import *


admin.site.site_header="Storefront Admin"
admin.site.site_title="Storefront Admin Portal"


class Product_Table(ImportExportModelAdmin):
    list_display = ('title', 'image_preview', 'inventory', 'unit_price','collection','last_update')
    list_filter = ('collection',)
    search_fields = ('title','inventory','description')
    ordering = ('title',)
    readonly_fields = ('image_preview',)

    @admin.display(description='Image')
    def image_preview(self, obj):
        if obj.image:
            return format_html('<img src="{}" style="height: 48px; width: 48px; object-fit: cover; border-radius: 6px;" />', obj.image.url)
        return '-'

class Orders_table(ImportExportModelAdmin):
    list_display = ('customer','payment_status','placed_at')
    list_filter = ('payment_status','placed_at')
    search_fields = ('customer__first_name', 'customer__last_name')
    ordering = ('placed_at',)
    
class Collection_Table(ImportExportModelAdmin):
    list_display = ('title', 'featured_product', 'products_count')
    list_filter = ('featured_product',)
    search_fields = ('title',)
    ordering = ('title',)

    @admin.display(ordering='products_count')
    def products_count(self, collection):
        return collection.products_count

    def get_queryset(self, request):
        return super().get_queryset(request).annotate(
            products_count=Count('product')
        )

admin.site.register(Collection,Collection_Table)
admin.site.register(Product,Product_Table)
admin.site.register(Order,Orders_table)
