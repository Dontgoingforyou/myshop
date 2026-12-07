from django.shortcuts import get_object_or_404
from django.views.generic import DetailView, ListView

from .models import Category, Product
from cart.forms import CartAddProductForm


class ProductListView(ListView):
    context_object_name = 'products'
    template_name = 'shop/product/list.html'

    def get_queryset(self):
        products = Product.objects.filter(available=True)
        category_slug = self.kwargs.get('category_slug')
        if category_slug:
            self.category = get_object_or_404(Category, slug=category_slug)
            return products.filter(category=self.category)
        self.category = None
        return products

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = self.category
        context['categories'] = Category.objects.all()
        return context


class ProductDetailView(DetailView):
    context_object_name = 'product'
    template_name = 'shop/product/detail.html'

    def get_queryset(self):
        return Product.objects.filter(available=True).select_related('category')

    def get_object(self, queryset=None):
        return get_object_or_404(
            queryset or self.get_queryset(),
            id=self.kwargs['id'],
            slug=self.kwargs['slug'],
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['cart_product_form'] = CartAddProductForm()
        return context
