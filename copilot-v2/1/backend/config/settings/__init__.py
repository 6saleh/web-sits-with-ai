
"""
Django settings for ecommerce platform.
"""

import os
from decouple import config

# Environment detection
ENV = config('DJANGO_ENV', default='development')

if ENV == 'production':
    from .production import *
elif ENV == 'testing':
    from .testing import *
else:
    from .development import *
