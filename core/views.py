from django.shortcuts import render, get_object_or_404,redirect
from .models import *
from django.db.models import Count, Prefetch
from django.core.paginator import Paginator
from . forms import ReviewForm
# Create your views here.
def index(request):
    offer=OfferProduct.objects.filter(is_active=True)
    # category = Category.objects.annotate(subcategory_count = Count('subcategory'))
    category = Category.objects.annotate(subcategory_count = Count('subcategory')).prefetch_related(Prefetch('subcategory_set', queryset = SubCategory.objects.annotate(product_count = Count('product'))))
   
    subcategory_id = request.GET.get('subcategory')
    min_price = request.GET.get('min')
    max_price = request.GET.get('max')
    if subcategory_id and min_price and max_price:
        product = Product.objects.filter(subcategory = subcategory_id, price__range = (min_price, max_price))
    elif min_price and max_price and not subcategory_id:
        product = Product.objects.filter(price__range = (min_price,max_price))
    elif subcategory_id:
        product = Product.objects.filter(subcategory = subcategory_id)
    else:
        product = Product.objects.all()
    paginator = Paginator(product, 2) # total no of product shown in pages here is 2
    page_n = request.GET.get('page') # http://127.0.0.1:8000/?page=2
    data = paginator.get_page(page_n)

    # return no of pages created 
    # starts from zero
    total = data.paginator.num_pages 
    context={
        'offer':offer,
        'category':category,
        'product' : product,
        'data' : data,
        'num' : [i+1 for i in range(total)] # 1,2,3
    }
    
    return render(request,'core/index.html',context)
def cart(request):
    return render(request,'core/cart.html'),


def product_detail(request, id):
    product = get_object_or_404(Product, id = id)
    reviews = product.reviews.all()
    review_count = product.reviews.all().count()

    form = ReviewForm()
    if request.method == 'POST':
        form = ReviewForm(data = request.POST)
        if form.is_valid():
             # for delaying form save
            review = form.save(commit=False)

            # assigning value because both product and user is foriegn key
            review.product = product
            review.user = request.user
            review.save()
            return redirect("product_detail", id = product.id)

    context = {
        'product' : product,
        'form' : form,
        'reviews' : reviews,
        'range' : range(1,6),
        'review_count' : review_count
    }
    return render(request, 'core/product_detail.html', context) 



'''
add to cart
'''

from django.contrib.auth.decorators import login_required
from cart.cart import Cart
@login_required(login_url="log_in")
def cart_add(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.add(product=product)
    return redirect("index")


@login_required(login_url="log_in")
def item_clear(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.remove(product)
    return redirect("cart_detail")


@login_required(login_url="log_in")
def item_increment(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.add(product=product)
    return redirect("cart_detail")


@login_required(login_url="log_in")
def item_decrement(request, id):
    cart = Cart(request)
    product = Product.objects.get(id=id)
    cart.decrement(product=product)
    return redirect("cart_detail")


@login_required(login_url="log_in")
def cart_clear(request):
    cart = Cart(request)
    cart.clear()
    return redirect("cart_detail")


@login_required(login_url="log_in")
def cart_detail(request):
    return render(request, 'core/cart.html')