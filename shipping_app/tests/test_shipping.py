import pytest
from services.carrier_rate_service import CarrierRateService
from services.shipping_service import ShippingService

@pytest.fixture
def carrier_rate_service():
    return CarrierRateService()

@pytest.fixture
def shipping_service(carrier_rate_service):
    return ShippingService(carrier_rate_service)

def test_calculate_shipping_ground(shipping_service):
    result = shipping_service.calculate_shipping(
        weight=10,
        dimensions={'l': 10, 'w': 5, 'h': 6},
        service_type='Ground'
    )
    
    assert result['fedex_cost'] is not None
    assert result['ups_cost'] is not None
    assert result['suggested_carrier'] in ['FedEx', 'UPS']

def test_calculate_shipping_express(shipping_service):
    result = shipping_service.calculate_shipping(
        weight=10,
        dimensions={'l': 10, 'w': 5, 'h': 6},
        service_type='Express'
    )
    
    assert result['fedex_cost'] is not None
    assert result['ups_cost'] is not None
    assert result['suggested_carrier'] in ['FedEx', 'UPS']

def test_carrier_override(shipping_service):
    shipment_id = "test123"
    override_result = shipping_service.override_carrier(
        shipment_id=shipment_id,
        carrier="UPS"
    )
    
    assert override_result['status'] == 'success'
    assert override_result['data']['carrier'] == 'UPS'
    
    # Verify the override was stored
    carrier = shipping_service.get_carrier_for_shipment(shipment_id)
    assert carrier == 'UPS'

def test_invalid_carrier_override(shipping_service):
    with pytest.raises(ValueError):
        shipping_service.override_carrier(
            shipment_id="test123",
            carrier="INVALID"
        )

def test_dimensional_weight_calculation(carrier_rate_service):
    # Test case where dimensional weight is greater than actual weight
    large_package = {
        'carrier': 'fedex',
        'service_type': 'Ground',
        'weight': 5,  # Light but large package
        'dimensions': {'l': 20, 'w': 20, 'h': 20}  # 8000/166 ≈ 48.19 dimensional weight
    }
    
    cost = carrier_rate_service.calculate_total_rate(
        large_package['carrier'],
        large_package['service_type'],
        large_package['weight'],
        large_package['dimensions']
    )
    
    # Cost should be based on dimensional weight, not actual weight
    assert cost > carrier_rate_service.get_rate('fedex', 'Ground')['base_rate'] * large_package['weight'] 