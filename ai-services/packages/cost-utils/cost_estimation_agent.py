import math
import logging
from typing import List, Dict, Any
from pydantic import BaseModel, Field

logger = logging.getLogger("cost_estimation_agent")


class CostEstimationInput(BaseModel):
    hazard_type: str = "Pothole"  # Pothole, Road Crack, Missing Manhole, Faded Zebra Crossing, Waterlogging
    hazard_size_sq_m: float = Field(default=2.0, ge=0.1)
    depth_meters: float = Field(default=0.1, ge=0.01)
    urgency_level: str = "HIGH"  # ROUTINE, URGENT, EMERGENCY


class CostLineItem(BaseModel):
    item_category: str  # Concrete, Asphalt, Paint, Steel, Labor, Transport, Machinery, Fuel
    description: str
    quantity: float
    unit: str  # kg, m3, liters, hours, trips
    unit_rate: float
    total_cost: float


class RepairQuotationResponse(BaseModel):
    quotation_id: str
    hazard_type: str
    hazard_size_sq_m: float
    estimated_repair_time_hours: float
    line_items: List[CostLineItem]
    subtotal_cost: float
    contingency_cost: float
    tax_cost: float
    total_estimated_cost: float
    currency: str = "INR"


class CostEstimationAIAgent:
    """
    Agentic Municipal Engineering Cost Estimation & Material Breakdown Engine.
    Estimates 9 operational cost drivers:
      1. Concrete
      2. Asphalt
      3. Paint
      4. Steel
      5. Labor
      6. Transport
      7. Machinery
      8. Fuel
      9. Repair Time (Hours)
    """

    # Base Rates in INR (Indian Rupees)
    RATES = {
        "asphalt_per_kg": 25.0,            # ₹25 / kg hot asphalt mix
        "concrete_per_m3": 5500.0,         # ₹5500 / m3 ready-mix concrete
        "paint_per_liter": 350.0,          # ₹350 / liter thermoplastic road paint
        "steel_per_kg": 75.0,              # ₹75 / kg structural steel / rebar
        "labor_per_hour": 300.0,           # ₹300 / hr per skilled worker
        "transport_per_trip": 1500.0,      # ₹1500 per hauling trip
        "machinery_per_hour": 800.0,       # ₹800 / hr compactors/cutters
        "fuel_per_liter": 95.0,            # ₹95 / liter diesel
    }

    def generate_quotation(self, input_data: CostEstimationInput) -> RepairQuotationResponse:
        line_items: List[CostLineItem] = []
        area = max(0.1, input_data.hazard_size_sq_m)
        depth = max(0.02, input_data.depth_meters)
        volume_m3 = area * depth

        hazard_lower = input_data.hazard_type.lower()

        # 1. Repair Time Calculation (Hours)
        if "pothole" in hazard_lower:
            repair_hours = round(max(1.5, area * 1.2), 1)
        elif "crack" in hazard_lower:
            repair_hours = round(max(1.0, area * 0.8), 1)
        elif "manhole" in hazard_lower:
            repair_hours = 4.0
        elif "zebra" in hazard_lower or "paint" in hazard_lower or "lane" in hazard_lower:
            repair_hours = round(max(1.0, area * 0.5), 1)
        else:
            repair_hours = round(max(2.0, area * 1.5), 1)

        # 2. Material Line Items (Concrete, Asphalt, Paint, Steel)
        if "pothole" in hazard_lower or "crack" in hazard_lower:
            asphalt_kg = round(volume_m3 * 2300.0, 1)  # 2300 kg/m3 density of asphalt
            asphalt_cost = round(asphalt_kg * self.RATES["asphalt_per_kg"], 2)
            line_items.append(CostLineItem(
                item_category="Asphalt",
                description="Hot Mix Bituminous Asphalt Surface Patching",
                quantity=asphalt_kg,
                unit="kg",
                unit_rate=self.RATES["asphalt_per_kg"],
                total_cost=asphalt_cost,
            ))
            
            # Sub-base gravel/concrete
            concrete_vol = round(volume_m3 * 0.3, 2)
            concrete_cost = round(concrete_vol * self.RATES["concrete_per_m3"], 2)
            line_items.append(CostLineItem(
                item_category="Concrete",
                description="Concrete Base Sub-layer Fill",
                quantity=concrete_vol,
                unit="m3",
                unit_rate=self.RATES["concrete_per_m3"],
                total_cost=concrete_cost,
            ))

        elif "manhole" in hazard_lower:
            steel_kg = 45.0  # Frame weight
            steel_cost = round(steel_kg * self.RATES["steel_per_kg"], 2)
            line_items.append(CostLineItem(
                item_category="Steel",
                description="Heavy Duty Ductile Cast Iron Manhole Frame & Reinforcement",
                quantity=steel_kg,
                unit="kg",
                unit_rate=self.RATES["steel_per_kg"],
                total_cost=steel_cost,
            ))

            concrete_vol = 0.5
            concrete_cost = round(concrete_vol * self.RATES["concrete_per_m3"], 2)
            line_items.append(CostLineItem(
                item_category="Concrete",
                description="High Grade Concrete Surround & Bedding",
                quantity=concrete_vol,
                unit="m3",
                unit_rate=self.RATES["concrete_per_m3"],
                total_cost=concrete_cost,
            ))

        elif "zebra" in hazard_lower or "paint" in hazard_lower or "lane" in hazard_lower:
            paint_liters = round(area * 1.5, 1)
            paint_cost = round(paint_liters * self.RATES["paint_per_liter"], 2)
            line_items.append(CostLineItem(
                item_category="Paint",
                description="Retroreflective Thermoplastic Road Marking Paint",
                quantity=paint_liters,
                unit="liters",
                unit_rate=self.RATES["paint_per_liter"],
                total_cost=paint_cost,
            ))

        # 3. Labor Cost (3 workers for repair_hours)
        num_workers = 3
        total_labor_hours = num_workers * repair_hours
        labor_cost = round(total_labor_hours * self.RATES["labor_per_hour"], 2)
        line_items.append(CostLineItem(
            item_category="Labor",
            description=f"Field Engineering Crew ({num_workers} Workers x {repair_hours} hrs)",
            quantity=total_labor_hours,
            unit="hours",
            unit_rate=self.RATES["labor_per_hour"],
            total_cost=labor_cost,
        ))

        # 4. Transport Cost
        trips = 2.0  # Material delivery & debris hauling
        transport_cost = round(trips * self.RATES["transport_per_trip"], 2)
        line_items.append(CostLineItem(
            item_category="Transport",
            description="Material Delivery Truck & Debris Hauling Logistics",
            quantity=trips,
            unit="trips",
            unit_rate=self.RATES["transport_per_trip"],
            total_cost=transport_cost,
        ))

        # 5. Machinery Cost (Vibratory Compactor / Road Cutter)
        machinery_cost = round(repair_hours * self.RATES["machinery_per_hour"], 2)
        line_items.append(CostLineItem(
            item_category="Machinery",
            description="Vibratory Roller Compactor & Asphalt Cutter Equipment Rental",
            quantity=repair_hours,
            unit="hours",
            unit_rate=self.RATES["machinery_per_hour"],
            total_cost=machinery_cost,
        ))

        # 6. Fuel Cost (Diesel)
        fuel_liters = round(repair_hours * 4.5 + 10.0, 1)
        fuel_cost = round(fuel_liters * self.RATES["fuel_per_liter"], 2)
        line_items.append(CostLineItem(
            item_category="Fuel",
            description="Diesel Fuel for Equipment & Transit Vehicles",
            quantity=fuel_liters,
            unit="liters",
            unit_rate=self.RATES["fuel_per_liter"],
            total_cost=fuel_cost,
        ))

        # Totals Calculation
        subtotal = round(sum(item.total_cost for item in line_items), 2)
        contingency_rate = 0.15 if input_data.urgency_level.upper() == "EMERGENCY" else 0.10
        contingency_cost = round(subtotal * contingency_rate, 2)
        tax_cost = round((subtotal + contingency_cost) * 0.05, 2)  # 5% GST/Municipal tax
        total_cost = round(subtotal + contingency_cost + tax_cost, 2)

        import secrets
        quotation_id = f"QUO-{secrets.token_hex(4).upper()}"

        return RepairQuotationResponse(
            quotation_id=quotation_id,
            hazard_type=input_data.hazard_type,
            hazard_size_sq_m=area,
            estimated_repair_time_hours=repair_hours,
            line_items=line_items,
            subtotal_cost=subtotal,
            contingency_cost=contingency_cost,
            tax_cost=tax_cost,
            total_estimated_cost=total_cost,
            currency="INR",
        )
