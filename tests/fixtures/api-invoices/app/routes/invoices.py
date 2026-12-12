from fastapi import APIRouter

router = APIRouter()


@router.get("/orgs/{org_id}/invoices/{invoice_id}")
def get_invoice(org_id: str, invoice_id: str) -> dict[str, str]:
    # TODO: load from DB, check the caller belongs to org_id
    return {"id": invoice_id, "org_id": org_id}
