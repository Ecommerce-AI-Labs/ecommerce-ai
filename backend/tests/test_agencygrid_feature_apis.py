from datetime import datetime
from app.routers import inventory, finance, ai_conversations
from app.models import ShopifyProduct
from app.feature_models import FinancialTransactionDB, AIConversationDB

def _client(make_client, *routers, test_db):
    c=make_client(*routers)
    def override(): yield test_db
    for r in routers:
        if hasattr(r,'get_db'): c.app.dependency_overrides[r.get_db]=override
    from app.tenant_access import get_db_session
    from app.routers import inventory, finance, ai_conversations, commerce
    c.app.dependency_overrides[get_db_session]=override
    for module in (inventory, finance, ai_conversations, commerce): c.app.dependency_overrides[module.get_db]=override
    return c

def test_inventory_adjustment_history_and_alert(make_client,seed_business,seed_store,test_db):
    b=seed_business(); s=seed_store(b.id)
    p=ShopifyProduct(store_id=s.id,shopify_id='p-1',title='Widget',status='active',total_inventory=8,variants=[])
    test_db.add(p); test_db.commit(); test_db.refresh(p)
    c=_client(make_client,inventory.router,test_db=test_db)
    r=c.post(f'/inventory/stores/{s.id}/products/{p.id}/adjust',json={'quantity_delta':-3,'reason':'Damaged stock'})
    assert r.status_code==201 and r.json()['quantity_after']==5
    assert c.get(f'/inventory/stores/{s.id}/movements').json()['total']==1
    assert c.put(f'/inventory/stores/{s.id}/products/{p.id}/alert',json={'threshold':4}).status_code==200

def test_finance_crud_and_summary(make_client,seed_business,test_db):
    b=seed_business(); c=_client(make_client,finance.router,test_db=test_db); base=f'/businesses/{b.id}/finance'
    payload={'transaction_type':'income','category':'Sales','description':'Consulting','amount':1200,'transaction_date':datetime(2026,1,1).isoformat()}
    created=c.post(base+'/transactions',json=payload); assert created.status_code==201
    tid=created.json()['id']; assert c.get(base+'/summary').json()['net_cash_flow']==1200
    assert c.patch(f'{base}/transactions/{tid}',json={'amount':900}).json()['amount']==900
    assert c.delete(f'{base}/transactions/{tid}').status_code==200

def test_ai_conversation_persistence_and_recommendation_decision(make_client,seed_business,test_db):
    b=seed_business(); c=_client(make_client,ai_conversations.router,test_db=test_db); base=f'/businesses/{b.id}/ai'
    conv=c.post(base+'/conversations',json={'title':'Revenue analysis'}); assert conv.status_code==201
    cid=conv.json()['id']; msg=c.post(f'{base}/conversations/{cid}/messages',json={'content':'Why did revenue fall?'})
    assert msg.status_code==201
    assert len(c.get(f'{base}/conversations/{cid}').json()['messages'])==1


def test_commerce_product_filters_and_summary(make_client, seed_business, seed_store, test_db):
    from app.routers import commerce
    from app.models import ShopifyOrder
    b = seed_business(); store = seed_store(b.id)
    test_db.add_all([
        ShopifyProduct(store_id=store.id, shopify_id='p-a', title='Alpha Widget', status='active', total_inventory=12, variants=[]),
        ShopifyProduct(store_id=store.id, shopify_id='p-b', title='Beta Widget', status='draft', total_inventory=2, variants=[]),
    ])
    test_db.add(ShopifyOrder(store_id=store.id, shopify_id='o-a', order_name='#1001', created_at=datetime(2026, 1, 2), total_price=100, currency='USD', line_items=[]))
    test_db.add(ShopifyOrder(store_id=store.id, shopify_id='o-b', order_name='#1002', created_at=datetime(2026, 1, 3), total_price=200, currency='EUR', line_items=[]))
    test_db.commit()
    c = _client(make_client, commerce.router, test_db=test_db)
    response = c.get(f'/stores/{store.id}/products', params={'q': 'Widget', 'min_inventory': 5, 'sort': 'inventory', 'direction': 'desc'})
    assert response.status_code == 200
    assert response.json()['total'] == 1
    assert response.json()['items'][0]['title'] == 'Alpha Widget'
    summary = c.get(f'/stores/{store.id}/commerce-summary').json()
    assert summary['orders'] == 2
    assert summary['sales_by_currency']['USD']['gross_sales'] == 100
    assert summary['sales_by_currency']['EUR']['gross_sales'] == 200


def test_finance_summary_does_not_mix_currencies_and_rejects_foreign_store(make_client, seed_business, seed_store, test_db):
    b = seed_business(); other = seed_business(owner='owner-2'); store = seed_store(other.id)
    c = _client(make_client, finance.router, test_db=test_db)
    base = f'/businesses/{b.id}/finance'
    for currency, amount in [('USD', 100), ('EUR', 200)]:
        response = c.post(base + '/transactions', json={
            'transaction_type': 'income', 'category': 'Sales', 'description': 'Sale',
            'amount': amount, 'currency': currency, 'transaction_date': datetime(2026, 1, 1).isoformat()
        })
        assert response.status_code == 201
    summary = c.get(base + '/summary').json()
    assert summary['by_currency']['USD']['income'] == 100
    assert summary['by_currency']['EUR']['income'] == 200
    assert 'net_cash_flow' not in summary
    invalid = c.post(base + '/transactions', json={
        'transaction_type': 'income', 'category': 'Sales', 'description': 'Wrong tenant',
        'amount': 10, 'store_id': store.id, 'transaction_date': datetime(2026, 1, 1).isoformat()
    })
    assert invalid.status_code == 422


def test_inventory_variant_adjustment_and_cost_valuation(make_client, seed_business, seed_store, test_db):
    b = seed_business(); store = seed_store(b.id)
    product = ShopifyProduct(store_id=store.id, shopify_id='p-cost', title='Costed item', status='active', total_inventory=5, variants=[
        {'shopify_id': 'gid://shopify/ProductVariant/1', 'sku': 'SKU-1', 'inventory_quantity': 5, 'unit_cost': 4.5, 'currency': 'USD'}
    ])
    test_db.add(product); test_db.commit(); test_db.refresh(product)
    c = _client(make_client, inventory.router, test_db=test_db)
    adjusted = c.post(f'/inventory/stores/{store.id}/products/{product.id}/adjust', json={
        'quantity_delta': -2, 'reason': 'Damaged units', 'variant_id': 'gid://shopify/ProductVariant/1'
    })
    assert adjusted.status_code == 201
    test_db.refresh(product)
    assert product.total_inventory == 3
    assert product.variants[0]['inventory_quantity'] == 3
    valuation = c.get(f'/inventory/businesses/{b.id}/valuation').json()
    assert valuation['inventory_cost_value_by_currency']['USD'] == 13.5
    assert valuation['valuation_status'] == 'complete'


def test_finance_period_comparison_is_currency_aware(make_client, seed_business, test_db):
    b = seed_business(); c = _client(make_client, finance.router, test_db=test_db)
    base = f'/businesses/{b.id}/finance'
    records = [
        ('income', 100, 'USD', datetime(2026, 1, 10)),
        ('expense', 25, 'USD', datetime(2026, 1, 11)),
        ('income', 80, 'USD', datetime(2025, 1, 10)),
        ('income', 50, 'EUR', datetime(2025, 1, 10)),
    ]
    for kind, amount, currency, day in records:
        response = c.post(base + '/transactions', json={
            'transaction_type': kind, 'category': 'Ops', 'description': 'Period test',
            'amount': amount, 'currency': currency, 'transaction_date': day.isoformat()
        })
        assert response.status_code == 201
    comparison = c.get(base + '/period-comparison', params={
        'current_from': '2026-01-01T00:00:00', 'current_to': '2026-01-31T23:59:59',
        'previous_from': '2025-01-01T00:00:00', 'previous_to': '2025-01-31T23:59:59'
    }).json()
    assert comparison['current_period']['by_currency']['USD']['net_cash_flow'] == 75
    assert comparison['previous_period']['by_currency']['USD']['net_cash_flow'] == 80
    assert comparison['previous_period']['by_currency']['EUR']['net_cash_flow'] == 50
