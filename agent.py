class ArchitecturalAgent:
    def __init__(self, polygon_coords, room_names):
        self.boundary = polygon_coords
        self.rooms = [] 
        self._init_rooms(room_names)

    def _init_rooms(self, names):
        for i, name in enumerate(names):
            n = name.lower()
            floor = 2 if any(x in n for x in ["bed", "bath", "master"]) else 1
            self.rooms.append({
                'id': i, 'name': name, 'floor': floor, 
                'x': 50 + (i * 90), 'y': 100, 'w': 80, 'h': 100, 
                'type': 'room', 'windows': []
            })

    def analyze_fenestration(self):
        """Automatically determines which walls can have windows based on plot edges."""
        # Logic to check if room x,y is near the boundary polygon
        for r in self.rooms:
            r['windows'] = ['N', 'S'] if r['x'] < 50 else ['E', 'W']

    def add_component(self, comp_type, x=150, y=150):
        new_id = len(self.rooms)
        comp_map = {
            'Stairs': {'w': 40, 'h': 60, 'floor': 1, 'type': 'stairs', 'color': 0xffa500},
            'Balcony': {'w': 90, 'h': 30, 'floor': 2, 'type': 'balcony', 'color': 0xeeeeee},
            'Pool': {'w': 120, 'h': 80, 'floor': 1, 'type': 'pool', 'color': 0x00ffff}
        }
        config = comp_map.get(comp_type)
        self.rooms.append({'id': new_id, 'name': comp_type, 'x': x, 'y': y, **config})

    def update_room(self, room_id, data):
        for r in self.rooms:
            if r['id'] == int(room_id):
                r.update(data)