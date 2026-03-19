"""
Data Simulator - Replaces all hardware with software simulation
No physical cameras, drones, or sensors needed!
"""
import random
import numpy as np
import cv2
from datetime import datetime
from typing import List, Dict, Tuple
from dataclasses import dataclass

# ============================================================================
# 1. VIDEO/CAMERA SIMULATION
# ============================================================================

class VideoSimulator:
    """Simulates camera feeds without physical cameras"""
    
    def __init__(self, scenario="flood"):
        self.scenario = scenario
        self.frame_count = 0
    
    def generate_frame(self) -> np.ndarray:
        """Generate a synthetic disaster scene frame"""
        # Create base image (720p)
        img = np.zeros((720, 1280, 3), dtype=np.uint8)
        
        # Add background
        img[:, :] = (100, 150, 100)  # Green terrain
        
        # Add scenario-specific elements
        if self.scenario == "flood":
            self._add_flood(img)
        elif self.scenario == "fire":
            self._add_fire(img)
        
        # Add people (victims)
        self._add_people(img, count=random.randint(10, 20))
        
        # Add vehicles
        self._add_vehicles(img, count=random.randint(3, 8))
        
        self.frame_count += 1
        return img
    
    def _add_flood(self, img):
        """Add flood water to scene"""
        water_level = 400 + int(50 * np.sin(self.frame_count * 0.1))
        img[water_level:, :] = (150, 100, 50)  # Blue water
    
    def _add_fire(self, img):
        """Add fire to scene"""
        fire_x, fire_y = 600, 300
        cv2.circle(img, (fire_x, fire_y), 100, (0, 100, 255), -1)  # Red fire
    
    def _add_people(self, img, count):
        """Add people to scene"""
        for _ in range(count):
            x = random.randint(50, 1200)
            y = random.randint(50, 600)
            # Draw person as colored rectangle
            cv2.rectangle(img, (x, y), (x+20, y+50), (0, 0, 255), -1)
    
    def _add_vehicles(self, img, count):
        """Add vehicles to scene"""
        for _ in range(count):
            x = random.randint(50, 1200)
            y = random.randint(50, 600)
            # Draw vehicle as colored rectangle
            cv2.rectangle(img, (x, y), (x+60, y+40), (255, 255, 0), -1)

# ============================================================================
# 2. DRONE SIMULATION
# ============================================================================

@dataclass
class VirtualDrone:
    """Simulates a drone without physical hardware"""
    id: str
    lat: float
    lon: float
    altitude: float = 100.0
    battery: float = 100.0
    status: str = "active"
    
    def move_to(self, target_lat: float, target_lon: float):
        """Simulate drone movement"""
        # Simple linear interpolation
        self.lat += (target_lat - self.lat) * 0.1
        self.lon += (target_lon - self.lon) * 0.1
        self.battery -= 0.1
        
        if self.battery <= 0:
            self.status = "failed"
    
    def to_dict(self):
        return {
            "id": self.id,
            "position": {"lat": self.lat, "lon": self.lon, "alt": self.altitude},
            "battery": self.battery,
            "status": self.status
        }

class DroneFleet:
    """Manages multiple virtual drones"""
    
    def __init__(self, num_drones=5, center_lat=40.7128, center_lon=-74.0060):
        self.drones = [
            VirtualDrone(
                id=f"drone_{i}",
                lat=center_lat + random.uniform(-0.01, 0.01),
                lon=center_lon + random.uniform(-0.01, 0.01)
            )
            for i in range(num_drones)
        ]
    
    def get_status(self) -> List[Dict]:
        """Get status of all drones"""
        return [drone.to_dict() for drone in self.drones]
    
    def simulate_failures(self, count: int):
        """Simulate random drone failures"""
        active = [d for d in self.drones if d.status == "active"]
        for drone in random.sample(active, min(count, len(active))):
            drone.status = "failed"
            drone.battery = 0

# ============================================================================
# 3. SENSOR SIMULATION
# ============================================================================

class WeatherSensor:
    """Simulates weather sensors"""
    
    def __init__(self, base_rainfall=50, base_temp=20):
        self.base_rainfall = base_rainfall
        self.base_temp = base_temp
        self.rainfall = base_rainfall
        self.temp = base_temp
    
    def get_reading(self) -> Dict:
        """Get simulated sensor reading"""
        # Add random variation
        self.rainfall += random.uniform(-2, 2)
        self.temp += random.uniform(-0.5, 0.5)
        
        return {
            "timestamp": datetime.now().isoformat(),
            "rainfall_mm": max(0, self.rainfall),
            "temperature_c": self.temp,
            "humidity": random.uniform(40, 90),
            "wind_speed": random.uniform(0, 30)
        }
    
    def modify_rainfall(self, increase_percent: float):
        """Modify rainfall for simulation"""
        self.rainfall = self.base_rainfall * (1 + increase_percent/100)

class TrafficSensor:
    """Simulates traffic sensors"""
    
    def __init__(self, road_id: str):
        self.road_id = road_id
        self.blocked = False
    
    def get_reading(self) -> Dict:
        """Get simulated traffic reading"""
        return {
            "road_id": self.road_id,
            "timestamp": datetime.now().isoformat(),
            "vehicle_count": 0 if self.blocked else random.randint(10, 50),
            "average_speed_kmh": 0 if self.blocked else random.uniform(20, 60),
            "blocked": self.blocked
        }
    
    def block(self):
        """Simulate road blockage"""
        self.blocked = True

# ============================================================================
# 4. LOCATION SIMULATION
# ============================================================================

class LocationSimulator:
    """Simulates GPS and location data"""
    
    def __init__(self, center_lat=40.7128, center_lon=-74.0060, radius_km=5):
        self.center_lat = center_lat
        self.center_lon = center_lon
        self.radius_km = radius_km
    
    def generate_random_location(self) -> Dict:
        """Generate random location within radius"""
        # Convert radius to degrees (approximate)
        radius_deg = self.radius_km / 111.0
        
        # Random angle and distance
        angle = random.uniform(0, 2 * np.pi)
        distance = random.uniform(0, radius_deg)
        
        lat = self.center_lat + distance * np.cos(angle)
        lon = self.center_lon + distance * np.sin(angle)
        
        return {"lat": lat, "lon": lon}
    
    def generate_victims(self, count=20) -> List[Dict]:
        """Generate victim locations"""
        return [
            {
                "id": f"victim_{i}",
                "location": self.generate_random_location(),
                "detected_at": datetime.now().isoformat(),
                "movement": random.choice(["none", "slow", "normal"])
            }
            for i in range(count)
        ]

# ============================================================================
# 5. EMERGENCY CALL SIMULATION
# ============================================================================

class EmergencyCallSimulator:
    """Simulates emergency calls"""
    
    CALL_TYPES = ["fire", "flood", "injury", "trapped", "medical"]
    URGENCY = ["low", "medium", "high", "critical"]
    
    def generate_call(self) -> Dict:
        """Generate simulated emergency call"""
        return {
            "call_id": f"call_{random.randint(1000, 9999)}",
            "timestamp": datetime.now().isoformat(),
            "type": random.choice(self.CALL_TYPES),
            "urgency": random.choice(self.URGENCY),
            "location": {
                "lat": 40.7128 + random.uniform(-0.01, 0.01),
                "lon": -74.0060 + random.uniform(-0.01, 0.01)
            },
            "description": self._generate_description()
        }
    
    def _generate_description(self) -> str:
        descriptions = [
            "Building on fire, people trapped",
            "Flooding in area, water rising",
            "Person injured, needs help",
            "Car accident, multiple vehicles",
            "Elderly person fallen"
        ]
        return random.choice(descriptions)

# ============================================================================
# 6. MASTER SIMULATOR
# ============================================================================

class MasterSimulator:
    """
    Master class that orchestrates all simulated data sources
    This replaces ALL hardware with software!
    """
    
    def __init__(self, scenario="flood"):
        self.scenario = scenario
        
        # Initialize all simulators
        self.video_sim = VideoSimulator(scenario)
        self.drone_fleet = DroneFleet(num_drones=5)
        self.weather_sensors = [WeatherSensor() for _ in range(3)]
        self.traffic_sensors = [TrafficSensor(f"road_{i}") for i in range(10)]
        self.location_sim = LocationSimulator()
        self.call_sim = EmergencyCallSimulator()
        
        self.time_elapsed = 0
        self.is_running = False
    
    def start(self, parameters: Dict = None):
        """Start simulation with optional parameters"""
        self.is_running = True
        
        if parameters:
            # Apply modifications
            if "rainfall_increase" in parameters:
                for sensor in self.weather_sensors:
                    sensor.modify_rainfall(parameters["rainfall_increase"])
            
            if "blocked_roads" in parameters:
                for road_id in parameters["blocked_roads"]:
                    for sensor in self.traffic_sensors:
                        if sensor.road_id == road_id:
                            sensor.block()
            
            if "failed_drones" in parameters:
                self.drone_fleet.simulate_failures(parameters["failed_drones"])
    
    def get_current_state(self) -> Dict:
        """Get current state of all simulated systems"""
        return {
            "timestamp": datetime.now().isoformat(),
            "scenario": self.scenario,
            "time_elapsed": self.time_elapsed,
            "video_frame": self.video_sim.generate_frame(),
            "drones": self.drone_fleet.get_status(),
            "weather": [s.get_reading() for s in self.weather_sensors],
            "traffic": [s.get_reading() for s in self.traffic_sensors],
            "victims": self.location_sim.generate_victims(20),
            "emergency_calls": [self.call_sim.generate_call() for _ in range(2)]
        }
    
    def step(self, dt: float = 1.0):
        """Advance simulation by dt seconds"""
        self.time_elapsed += dt
        return self.get_current_state()

# ============================================================================
# USAGE EXAMPLE
# ============================================================================

if __name__ == "__main__":
    # Create simulator
    simulator = MasterSimulator(scenario="flood")
    
    # Start with modifications
    simulator.start(parameters={
        "rainfall_increase": 30,  # +30% rainfall
        "blocked_roads": ["road_3", "road_7"],
        "failed_drones": 2
    })
    
    # Get current state
    state = simulator.get_current_state()
    
    print("Simulation State:")
    print(f"- Drones active: {len([d for d in state['drones'] if d['status'] == 'active'])}")
    print(f"- Weather sensors: {len(state['weather'])}")
    print(f"- Traffic sensors: {len(state['traffic'])}")
    print(f"- Victims detected: {len(state['victims'])}")
    print(f"- Emergency calls: {len(state['emergency_calls'])}")
    
    # Advance simulation
    for i in range(10):
        state = simulator.step(dt=1.0)
        print(f"Time: {state['time_elapsed']}s")
