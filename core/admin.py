from django.contrib import admin
from .models import OfferProduct,Category,Product,SubCategory, ProductImage
# Register your models here.
admin.site.register(OfferProduct)
# admin.site.register(Product)
admin.site.register(SubCategory)
admin.site.register(Category)



class ProductAdminImage(admin.TabularInline):
    model = ProductImage
    # add extra one image at once
    extra = 1


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['id', 'name', 'price', 'desc', 'category', 'subcategory']
    inlines = [ProductAdminImage]