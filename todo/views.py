# DRF APIs (for Postman or frontend framework use)
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from account.authentication import JWTauthentication
from .serializers import TodoSerializer

# Full-stack (AJAX + HTML) views
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from .models import Todo
from django.views.decorators.csrf import csrf_exempt


# GET and POST: /api/todos/
@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTauthentication])
def todo_list_create(request):
    if request.method == 'GET':
        todos = Todo.objects.filter(user=request.user)
        serializer = TodoSerializer(todos, many=True)
        return Response(serializer.data)

    elif request.method == 'POST':
        serializer = TodoSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


# GET, PUT, DELETE: /api/todos/<id>/
@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
@authentication_classes([JWTauthentication])
def todo_detail(request, pk):
    try:
        todo = Todo.objects.get(id=pk, user=request.user)
    except Todo.DoesNotExist:
        return Response({"message": "Todo not found"}, status=404)

    if request.method == 'GET':
        serializer = TodoSerializer(todo)
        return Response(serializer.data)

    elif request.method == 'PUT':
        serializer = TodoSerializer(todo, data=request.data)
        if serializer.is_valid():
            serializer.save(user=request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=400)

    elif request.method == 'DELETE':
        todo.delete()
        return Response({"message": "Todo deleted"}, status=204)



def todo_page(request):
    todos = Todo.objects.all().order_by("-id")
    return render(request, "todo/todo_page.html", {"todos": todos})


def create_todo(request):
    if request.method == "POST":
        title = request.POST.get("title")
        description = request.POST.get("description")

        if not title:
            return JsonResponse({"error": "Title is required"}, status=400)

        todo = Todo.objects.create(title=title, description=description)

        return JsonResponse({
            "message": "Todo created successfully",
            "todo": {
                "id": todo.id,
                "title": todo.title,
                "description": todo.description,
                "is_completed": todo.completed  # ✅ Fixed here
            }
        })

    return JsonResponse({"error": "Invalid request method"}, status=405)

def update_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        todo.title = request.POST.get("title", todo.title)
        todo.description = request.POST.get("description", todo.description)
        todo.is_completed = request.POST.get("is_completed") == "on"
        todo.save()
        return redirect("todo-page")
    return render(request, "todo/update_todo.html", {"todo": todo})

def delete_todo(request, pk):
    todo = get_object_or_404(Todo, pk=pk)
    if request.method == "POST":
        todo.delete()
        return redirect("todo-page")
    return JsonResponse({"error": "Invalid method"}, status=405)