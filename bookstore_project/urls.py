"""
URL configuration for bookstore_project project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from django.http import HttpResponse

def home(request):
    return HttpResponse("""
    <html>
        <head>
            <title>Bookstore API</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    max-width: 800px;
                    margin: 50px auto;
                    padding: 20px;
                }
                h1 { color: #2c3e50; }
                .endpoint {
                    background: #f8f9fa;
                    padding: 10px;
                    margin: 10px 0;
                    border-left: 4px solid #3498db;
                }
                a { color: #3498db; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h1>🚀 Bookstore API - Production</h1>
            <p>Welcome to Bookstore API running on Docker with Django + PostgreSQL + Nginx + Gunicorn</p>
            
            <h2>Available Endpoints:</h2>
            <div class="endpoint">
                <strong>Admin Panel:</strong> <a href="/admin/">/admin/</a>
            </div>
            <div class="endpoint">
                <strong>Health Check:</strong> <a href="/health/">/health/</a>
            </div>
            
            <h2>Tech Stack:</h2>
            <ul>
                <li>Django 5.2.8</li>
                <li>PostgreSQL 16</li>
                <li>Python 3.13</li>
                <li>Nginx (Reverse Proxy)</li>
                <li>Gunicorn (WSGI Server)</li>
                <li>Docker Compose</li>
            </ul>
        </body>
    </html>
    """)

urlpatterns = [
    path('', home, name='home'),
    path('admin/', admin.site.urls),
]
