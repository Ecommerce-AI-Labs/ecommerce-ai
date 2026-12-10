from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from app.database import SessionLocal
from app.security import get_current_user
from app.saas_models import BusinessMembershipDB, AgencyClientDB
from app.models import StoreSnapshotDB
from app.services.forecasting import forecast_store_snapshots
from app.config import settings

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _access(db, business_id: int, uid: str):
    member = db.query(BusinessMembershipDB).filter_by(business_id=business_id, user_id=uid).first()
    agency = db.query(AgencyClientDB).filter_by(
        business_id=business_id, agency_user_id=uid
    ).filter(AgencyClientDB.approved_at.isnot(None)).first()
    if not member and not agency:
        raise HTTPException(status_code=403, detail="Business access denied")


class AskRequest(BaseModel):
    business_id: int
    question: str = Field(min_length=2, max_length=4000)


@router.post("/ask")
def ask_business(payload: AskRequest, user: dict = Depends(get_current_user),
                 db: Session = Depends(get_db)):
    _access(db, payload.business_id, str(user["sub"]))
    try:
        from integrations.shopify.analytics import get_shopify_analytics
        from app.saas_models import StoreDB
        stores = db.query(StoreDB).filter_by(business_id=payload.business_id, is_active=True).all()
        if not stores:
            return {"answer": "This business has no connected stores yet.", "source": "business_data"}
        # Legacy Shopify tables are not yet store-scoped; only one-store business queries are enabled.
        if len(stores) != 1 or stores[0].platform != "shopify":
            raise HTTPException(status_code=409, detail="AI data aggregation requires store-scoped integration tables.")
        data = get_shopify_analytics(db)
        if not settings.openai_api_key:
            from question_engine import understand_question
            from data_selector import select_relevant_data
            from query_engine import answer_business_question
            understanding = understand_question(payload.question)
            selected = select_relevant_data(
                intent=understanding.get("intent", "unknown"),
                store_data={"store_summary": data["store_summary"]},
                product_data=data["products"],
                customer_data=data["customers"],
                historical_snapshots=[],
            )
            return {"understanding": understanding,
                    "answer": answer_business_question(intent=understanding.get("intent", "unknown"),
                                                       selected_data=selected),
                    "source": "local_analytics"}
        from openai import OpenAI
        client = OpenAI(api_key=settings.openai_api_key)
        response = client.chat.completions.create(
            model=settings.openai_model,
            messages=[
                {"role": "system", "content": "You are an e-commerce business analyst. Answer only from the supplied business data. State when data is missing. Do not invent metrics."},
                {"role": "user", "content": "Business data:\n" + __import__("json").dumps(data, default=str) +
                 "\n\nQuestion: " + payload.question},
            ],
            temperature=0.2,
        )
        return {"answer": response.choices[0].message.content, "source": "openai"}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=502, detail="AI assistant could not process this request") from exc


@router.get("/forecast/{business_id}")
def forecast_business(business_id: int, periods: int = 6,
                      user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    _access(db, business_id, str(user["sub"]))
    snapshots = db.query(StoreSnapshotDB).order_by(StoreSnapshotDB.snapshot_date.asc()).all()
    return {"business_id": business_id, **forecast_store_snapshots(snapshots, periods)}
