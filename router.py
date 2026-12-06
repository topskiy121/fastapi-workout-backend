from celery_app import celery_app
from celery.result import AsyncResult
from celery_app import send_celery_notification
from auth import get_current_user
import json
import asyncio
from fastapi.encoders import jsonable_encoder
from redis_client import redis_client
from models import UserTable
from fastapi import APIRouter, HTTPException, status, Depends, BackgroundTasks
from schemas import SWorkoutAdd
from repository import WorkoutRepository

router = APIRouter(
    prefix="/workouts",
    tags=["Workouts"]
)

async def clear_workouts_cache(user_id: int):
    pattern=f"workouts:{user_id}:*"
    keys=await redis_client.keys(pattern)
    if keys:
        await redis_client.delete(*keys)

async def send_workout_notification(email: str, workout_title: str):
    print(f"Начинаю отправку уведомлния для {email}...")
    await asyncio.sleep(3)
    print(f"Уведомление о тренировке '{workout_title}' успешно отправлено!")

@router.post("", status_code=status.HTTP_201_CREATED)
async def add_workout(workout: SWorkoutAdd, background_tasks: BackgroundTasks, current_user: UserTable=Depends(get_current_user)):
    workout_id = await WorkoutRepository.add_workout(workout, current_user.id)
    await clear_workouts_cache(current_user.id)
    task=send_celery_notification.delay(current_user.email, workout.title)
    return {"ok": True, "workout_id": workout_id, "task_id": task.id}

@router.get("/tasks/{task_id}")
async def tas_id(task_id: str):
    task_result=AsyncResult(task_id, app=celery_app)
    if task_result.status == "SUCCESS":
        result=task_result.result
    else:
        result=None
    return {
        "task_id": task_result.id,
        "status": task_result.status,
        "result": result
        }

@router.get("")
async def get_workouts(
    current_user: UserTable = Depends(get_current_user),
    limit: int = 10,
    offset: int = 0,
    title: str | None=None,
    search: str |None=None
):
    cache_key=f"workouts:{current_user.id}:{limit}:{offset}:{title}:{search}"
    cached_data=await redis_client.get(cache_key)
    if cached_data is not None:
        print("CACHE HIT")
        return json.loads(cached_data)
    else:
        print("CACHE MISS")

        workouts = await WorkoutRepository.get_workouts(
            user_id=current_user.id,
            limit=limit,
            offset=offset,
            title=title,
            search=search
        )

        json_line=json.dumps(jsonable_encoder(workouts))
        await redis_client.set(cache_key, json_line, ex=60)
        return workouts

@router.get("/{workout_id}")
async def get_workouts_by_id(
    workout_id: int,
    current_user: UserTable=Depends(get_current_user)):
    cache_key=f"workouts:{current_user.id}:item:{workout_id}"
    cached_data=await redis_client.get(cache_key)
    if cached_data is not None:
        print("CACHE HIT")
        return json.loads(cached_data)
    else:
        print("CACHE MISS")
        workout = await WorkoutRepository.get_workouts_by_id(workout_id)
        if workout is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, 
                detail="Workout not found"
            )
        if workout.user_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, 
                detail="You do not have permission to view this workout."
            )
        json_line=json.dumps(jsonable_encoder(workout))
        await redis_client.set(cache_key, json_line, ex=60)
        return workout

@router.put("/{workout_id}")
async def update_workout_by_id(
    workout_id: int,
    workout_data: SWorkoutAdd,
    current_user: UserTable= Depends(get_current_user)
):
    workout=await WorkoutRepository.get_workouts_by_id(workout_id)

    
    if workout is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    if workout.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="You dont have permission to edit this workout"
        )
    
    updated_count = await WorkoutRepository.update_workout_by_id(workout_id, workout_data)
    await clear_workouts_cache(current_user.id)
    return {"status": "update"}

@router.delete("/{workout_id}")
async def delete_workout_by_id(
    workout_id: int,
    current_user: UserTable=Depends(get_current_user)
):
    
    workout=await WorkoutRepository.get_workouts_by_id(workout_id)
    
    #deleted_count = await WorkoutRepository.delete_workout_by_id(workout_id)
    
    if workout is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Workout not found"
        )

    if workout.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, 
            detail="You dont have permission to delete this workout"
        )
    
    await WorkoutRepository.delete_workout_by_id(workout_id)
    await clear_workouts_cache(current_user.id)
    return {"status": "deleted"}