"""A small FastAPI CRUD example for learning HTTP methods."""

from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Task API", description="Learn GET, POST, PUT, and DELETE.")


class TaskInput(BaseModel):
    title: str = Field(min_length=1, max_length=100)
    description: str | None = None
    completed: bool = False


class Task(TaskInput):
    id: int


# This is temporary storage: restarting the server clears all tasks.
tasks: dict[int, Task] = {}
next_task_id = 1


@app.get("/")
def home() -> dict[str, str]:
    return {"message": "Task API is running. Open /docs to try it."}


@app.get("/tasks", response_model=list[Task])
def list_tasks() -> list[Task]:
    """Read every task."""
    return list(tasks.values())


@app.get("/tasks/{task_id}", response_model=Task)
def get_task(task_id: int) -> Task:
    """Read one task by its ID."""
    task = tasks.get(task_id)
    if task is None:
        raise HTTPException(status_code=404, detail="Task not found")
    return task


@app.post("/tasks", response_model=Task, status_code=status.HTTP_201_CREATED)
def create_task(task_input: TaskInput) -> Task:
    """Create a task from a JSON request body."""
    global next_task_id
    task = Task(id=next_task_id, **task_input.model_dump())
    tasks[task.id] = task
    next_task_id += 1
    return task


@app.put("/tasks/{task_id}", response_model=Task)
def update_task(task_id: int, task_input: TaskInput) -> Task:
    """Replace all editable fields of an existing task."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    task = Task(id=task_id, **task_input.model_dump())
    tasks[task_id] = task
    return task


@app.delete("/tasks/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(task_id: int) -> None:
    """Remove a task. A successful response has no body."""
    if task_id not in tasks:
        raise HTTPException(status_code=404, detail="Task not found")
    del tasks[task_id]
