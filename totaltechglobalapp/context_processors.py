from .models import SEO

def seo_context(request):
    """
    This context processor fetches an SEO record based on the URL path.
    The logic assumes:
      - The home page ("/") uses a page_slug of 'home'.
      - Other pages have slugs that match the first part of the URL (e.g., /about/ → 'about').
    """
    path = request.path.strip('/')
    if not path:
        path = 'home'
    else:
        # For URLs with multiple segments, you could customize this logic:
        # Example: For /services/consulting/ you might choose to use 'services'
        path = path.split('/')[0]

    seo = SEO.objects.filter(page_slug=path).first()
    return {'seo_meta': seo}
