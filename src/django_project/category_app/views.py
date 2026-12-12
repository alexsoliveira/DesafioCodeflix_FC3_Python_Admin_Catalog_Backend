from django.shortcuts import render
from rest_framework import viewsets
from rest_framework.response import Response
from rest_framework.request import Request
from rest_framework.status import (
    HTTP_400_BAD_REQUEST, 
    HTTP_200_OK,
    HTTP_201_CREATED,
    HTTP_404_NOT_FOUND,
    HTTP_204_NO_CONTENT
)
from uuid import UUID
from django_project.permissions import IsAdmin, IsAuthenticated
from src.core.category.application.use_cases.list_category import (
    ListCategory,
    ListCategoryRequest,
)
from src.core.category.application.use_cases.exceptions import CategoryNotFound
from src.django_project.category_app.repository import DjangoORMCategoryRepository
from src.core.category.application.use_cases.get_category import (
    GetCategory,
    GetCategoryRequest
)
from .serializers import (
    ListCategoryResponseSerializer,
    RetrieveCategoryRequestSerializer,
    RetrieveCategoryResponseSerializer,
    CreateCategoryRequestSerializer,
    CreateCategoryResponseSerializer,
    UpdateCategoryRequestSerializer,
    DeleteCategoryRequestSerializer
)
from src.core.category.application.use_cases.create_category import (
    CreateCategory,
    CreateCategoryRequest
)
from src.core.category.application.use_cases.update_category import (
    UpdateCategory,
    UpdateCategoryRequest
)
from src.core.category.application.use_cases.delete_category import (
    DeleteCategory,
    DeleteCategoryRequest
)

class CategoryViewSet(viewsets.ViewSet):
    permission_classes = [IsAuthenticated & IsAdmin]  # Defina as permissões necessárias aqui, se houver

    def list(self, request: Request):
        order_by = request.query_params.get("order_by", "name")
        current_page = int(request.query_params.get("current_page", 1))

        use_case = ListCategory(repository=DjangoORMCategoryRepository())
        output = use_case.execute(request=ListCategoryRequest(
            order_by=order_by,
            current_page=current_page,
        ))

        serializer = ListCategoryResponseSerializer(instance=output)

        return Response(
            status=HTTP_200_OK,
            data=serializer.data,
        )
    def retrieve(self, request: Request, pk=None):
        serializer = RetrieveCategoryRequestSerializer(data={"id": pk})
        serializer.is_valid(raise_exception=True)
                
        use_case = GetCategory(repository=DjangoORMCategoryRepository())

        try:
            result = use_case.execute(request=GetCategoryRequest(id=serializer.validated_data["id"]))
        except CategoryNotFound:
            return Response(status=HTTP_404_NOT_FOUND)
        
        category_output = RetrieveCategoryResponseSerializer(instance=result)
        return Response(
            status=HTTP_200_OK, 
            data=category_output.data
        )
    
    def create(self, request: Request) -> Response:
        serializer = CreateCategoryRequestSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        input = CreateCategoryRequest(**serializer.validated_data)
        use_case = CreateCategory(repository=DjangoORMCategoryRepository())
        output = use_case.execute(request=input)

        return Response(
            status=HTTP_201_CREATED, 
            data=CreateCategoryResponseSerializer(instance=output).data
        )
    
    def update(self, request: Request, pk=None) -> Response:
        serializer = UpdateCategoryRequestSerializer(
            data={
                **request.data,
                "id": pk,
            }
        )
        serializer.is_valid(raise_exception=True)

        input = UpdateCategoryRequest(**serializer.validated_data)
        use_case = UpdateCategory(repository=DjangoORMCategoryRepository())
        try:
            use_case.execute(request=input)
        except CategoryNotFound:
            return Response(status=HTTP_404_NOT_FOUND)
        

        return Response(status=HTTP_204_NO_CONTENT)
    
    def destroy(self, request: Request, pk=None) -> Response:
        serializer = DeleteCategoryRequestSerializer(data={"id": pk})
        serializer.is_valid(raise_exception=True)

        use_case = DeleteCategory(repository=DjangoORMCategoryRepository())

        try:
            use_case.execute(request=DeleteCategoryRequest(id=serializer.validated_data["id"]))
        except CategoryNotFound:
            return Response(status=HTTP_404_NOT_FOUND)

        return Response(status=HTTP_204_NO_CONTENT)

    def partial_update(self, request: Request, pk: UUID=None) -> Response:
        serializer = UpdateCategoryRequestSerializer(
            data={            
                **request.data,
                "id": pk,
            }, partial=True
        )
        serializer.is_valid(raise_exception=True)

        input = UpdateCategoryRequest(**serializer.validated_data)
        use_case = UpdateCategory(repository=DjangoORMCategoryRepository())
        try:
            use_case.execute(request=input)
        except CategoryNotFound:
            return Response(status=HTTP_404_NOT_FOUND)
        

        return Response(status=HTTP_204_NO_CONTENT)

