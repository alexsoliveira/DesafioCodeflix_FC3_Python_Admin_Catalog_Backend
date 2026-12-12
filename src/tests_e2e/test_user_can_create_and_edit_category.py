import pytest
from rest_framework.test import APIClient

from src.django_project.category_app.models import Category as CategoryModel

@pytest.mark.django_db(transaction=True)
class TestCreateAndEditCategory:
    def setup_method(self):
        """Clean the database before each test."""
        CategoryModel.objects.all().delete()

    def test_user_can_create_and_edit_category(self, auth_client: APIClient) -> None:
        api_client = auth_client
    
        # Verifica que lista de categorias está vazia
        list_response = api_client.get('/api/categories/')
        assert list_response.data == {"data": [], "meta": {"current_page": 1, "per_page": 2, "total": 0}}

        # Cria uma categoria
        create_response = api_client.post(''
            '/api/categories/', 
            data={
                'name': 'Filme', 
                'description': 'Categoria para filmes'
            },
        )
        assert create_response.status_code == 201
        created_category_id = create_response.data["id"]
    
        # Verifica que categoria apareceu na listagem
        list_response = api_client.get('/api/categories/')
        assert list_response.data == {
            "data": [
                {
                    "id": str(created_category_id),
                    "name": "Filme",
                    "description": "Categoria para filmes",
                    "is_active": True
                }
            ],
            "meta": {"current_page": 1, "per_page": 2, "total": 1}
        }

        # Edita a categoria criada
        update_response = api_client.put(
            f'/api/categories/{created_category_id}/',
            data={
                'name': 'Filme', 
                'description': 'Categoria para filmes',
                'is_active': False
            }
        )
        assert update_response.status_code == 204

        # Verifica que categoria foi editada aparecendo na listagem
        list_response = api_client.get('/api/categories/')
        assert list_response.data == {
            "data": [
                {
                    "id": str(created_category_id),
                    "name": "Filme",
                    "description": "Categoria para filmes",
                    "is_active": False
                }
            ],
            "meta": {"current_page": 1, "per_page": 2, "total": 1}
        }

