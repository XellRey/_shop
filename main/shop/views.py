from django.db.models import Q
from django.shortcuts import render, get_object_or_404
from shop.models import Category, Product
from django.core.paginator import Paginator
# Create your views here.

PRODUCTS_PER_PAGE = 10

SORT_OPTIONS = {
    'new': ('Сначала новые', 'created_at'),
    'name': ('По названию', 'name'),
    'price_down': ('Сначала дешевле', 'price'),
    'price_up': ('Сначала дороже', '-price'),
}
DEFAULT_SORT = 'new'

def index(request, category_slug=None):
    ''' Показывает список товаров которые в наличии.

        Без category_slug покажет весь список,
        с ним только товары из категории '''

    category = None
    categories = Category.objects.all()
    products = Product.objects.filter(available=True).select_related('category')

    if category_slug:
        category = get_object_or_404(Category, slug=category_slug)
        products = products.filter(category=category)

    q = request.GET.get('q', '').strip()
    if q:
        products = products.filter(Q(name__icontains=q) | Q(description__icontains=q))

    sort = request.GET.get('sort', DEFAULT_SORT)
    if sort not in SORT_OPTIONS:
        sort = DEFAULT_SORT

    products = products.order_by(SORT_OPTIONS[sort][1], 'id')

    paginator = Paginator(products, PRODUCTS_PER_PAGE)
    page_obj = paginator.get_page(request.GET.get('page'))
    page_range = paginator.get_elided_page_range(
        page_obj.number, on_each_side=2, on_ends=1
    )

    params = request.GET.copy()
    params.pop('page', None)
    querystring = params.urlencode()

    data = {
        'categories': categories,
        'products': products,
        'category': category,
        'sort': sort,
        'q': q,
        'sort_choices': [(key, label) for key, (label, _) in SORT_OPTIONS.items()],
        'page_range': page_range,
        'page_obj': page_obj,
        'querystring': querystring,
    }
    return render(request, 'shop/index.html', data)


def product_detail(request, product_slug):
    """Страница товара, если товар закончился выдаст 404"""
    product = get_object_or_404(Product.objects.select_related('category'), slug=product_slug,
                                available=True)
    data = {
        'product': product,
    }
    return render(request, 'shop/product.html', data)


