from rest_framework.pagination import PageNumberPagination


class DefaultPagination(PageNumberPagination):
    page_size = 20
    page_size_query_param = "page_size"
    max_page_size = 100
    page_query_description = "Número de página a consultar (empieza en 1)."
    page_size_query_description = "Registros por página (20 por defecto, máximo 100)."