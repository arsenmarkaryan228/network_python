from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel


app = FastAPI()

ITEMS: dict[int, dict] = {}
NEXT_ID = 1
COUNTER: dict[int, int] = {}


class ItemCreate(BaseModel):
    name: str


class ItemUpdate(BaseModel):
    name: str = ""


# ═══════════════════════════════════════════════════════════
# ИСПРАВЛЯЙТЕ НИЖЕ
# ═══════════════════════════════════════════════════════════


@app.get("/items")
def list_items():
    return {"items": list(ITEMS.values())}


@app.get("/items/{item_id}")
def get_item(item_id: int):
    for item in ITEMS.values():
        if item["id"] == item_id:
            return item
    raise HTTPException(status_code=404, detail="item not found")


@app.post("/items", status_code=201)
def create_item(item: ItemCreate):
    global NEXT_ID
    index = NEXT_ID
    nex_item = {
        "id": index,
        "name": item.name
    }
    ITEMS[index] = nex_item
    NEXT_ID += 1
    COUNTER[index] = 0
    return {"id": index}


@app.get("/items/{item_id}/counter")
def get_counter(item_id: int):
    if item_id not in COUNTER:
        raise HTTPException(status_code=404, detail="item not found")
    COUNTER[item_id] += 1
    return {"counter": COUNTER[item_id]}


@app.put("/items/{item_id}")
def update_item(item_id: int, update: ItemUpdate):
    index = None
    for i, item in ITEMS.items():
        if item["id"] == item_id:
            index = i
            break

    if index is None:
        raise HTTPException(status_code=404, detail="item not found")

    else:
        new_item = {
            "id": item_id,
            "name": update.name
        }

        ITEMS[index] = new_item

        return new_item


@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    for i, item in ITEMS.items():
        if item["id"] == item_id:
            ITEMS.pop(i)
            if i in COUNTER:
                del COUNTER[i]
            return Response(status_code=204)
    raise HTTPException(status_code=404, detail="item not found")


@app.get("/divide")
def divide(a: int, b: int):
    if b == 0:
        raise HTTPException(status_code=400, detail="Cannot divide by zero")
    return {"result": a / b}


@app.get("/slow-sync")
async def slow_sync():
    import asyncio
    await asyncio.sleep(0.5)
    return {"status": "done"}
