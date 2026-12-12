from fastapi import APIRouter, Request

router = APIRouter()


@router.post("/webhooks/stripe")
async def stripe_webhook(request: Request) -> dict[str, bool]:
    payload = await request.json()
    # TODO: verify signature, mark invoice paid
    return {"received": bool(payload)}
