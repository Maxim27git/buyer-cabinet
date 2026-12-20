from django.urls import path

from cabinet import views

urlpatterns = [
    path("", views.order_page, name="order"),
    path("invoice.pdf", views.invoice_pdf, name="invoice_pdf"),
]
