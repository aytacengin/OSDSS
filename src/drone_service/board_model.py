"""UI-independent board selections, exact net relationships and source layers."""

from collections import defaultdict
from copy import deepcopy

from .board_reader import read_board


class BoardModel:
    """One decoded board. IDs are local to this file, never cross-board identities.

    Connection lines express shared net membership, not physical copper routing.
    Neither a component body nor a zero/unresolved net joins unrelated pins.
    """

    @classmethod
    def from_file(cls, path):
        return cls(read_board(path, include_geometry=True))

    def __init__(self, board):
        self.board = deepcopy(board)
        if not self.board["geometry"]["included"]:
            raise ValueError("Load board geometry before creating a view model")
        self.components = {c["id"]: c for c in self.board["components"]}
        self.nets = {n["id"]: n for n in self.board["nets"]}
        self.pins, self.component_pins, self.net_pins = {}, defaultdict(list), defaultdict(list)
        for kind, collection in (("pin", self.board["pins"]), ("pad", self.board["test_pads"])):
            for index, record in enumerate(collection):
                pin = {**record, "id": f"{kind}:{index}", "kind": kind}
                self.pins[pin["id"]] = pin
                if "component_id" in pin:
                    self.component_pins[pin["component_id"]].append(pin["id"])
                if pin["net_id"] != 0 and pin["net_resolved"] and pin["net_id"] in self.nets:
                    self.net_pins[pin["net_id"]].append(pin["id"])
        self.layers = tuple(sorted({g["layer"] for kind in ("lines", "arcs") for g in self.board["geometry"][kind]}))
        self.visible_layers = set(self.layers)

    def set_layer_visible(self, layer, visible):
        if layer not in self.layers:
            raise ValueError(f"Unknown source layer: {layer}")
        if type(visible) is not bool:
            raise ValueError("Layer visibility must be boolean")
        if visible:
            self.visible_layers.add(layer)
        else:
            self.visible_layers.discard(layer)

    def geometry(self):
        """Visible source geometry; pins have unknown layers and stay separate."""
        return {kind: [deepcopy(g) for g in self.board["geometry"][kind] if g["layer"] in self.visible_layers]
                for kind in ("lines", "arcs")}

    def component_geometry(self, component_id):
        """Return only the component's source strokes; never a pin-derived box."""
        if component_id not in self.components:
            raise ValueError(f"Unknown component ID: {component_id}")
        return deepcopy(self.components[component_id].get("body_geometry", {"lines": [], "arcs": []}))

    def select_net(self, net_id, *, anchor_pin=None):
        if net_id not in self.nets:
            raise ValueError(f"Unknown net: {net_id}")
        members = self.net_pins.get(net_id, [])
        if anchor_pin is not None and anchor_pin not in members:
            raise ValueError("Anchor pin does not belong to this resolved net")
        anchor = anchor_pin or (members[0] if members else None)
        component_ids = sorted({self.pins[p]["component_id"] for p in members if "component_id" in self.pins[p]})
        return {"kind": "net", "net": deepcopy(self.nets[net_id]), "pin_ids": list(members),
                "component_ids": component_ids,
                "links": [{"from_pin": anchor, "to_pin": p, "net_id": net_id} for p in members if p != anchor],
                "scope": "Logical shared-net relationships; not physical trace paths"}

    def select_pin(self, pin_id):
        if pin_id not in self.pins:
            raise ValueError(f"Unknown pin: {pin_id}")
        pin = self.pins[pin_id]
        if pin_id in self.net_pins.get(pin["net_id"], []):
            selection = self.select_net(pin["net_id"], anchor_pin=pin_id)
        else:
            selection = {"net": None, "pin_ids": [pin_id],
                         "component_ids": [pin["component_id"]] if "component_id" in pin else [],
                         "links": [], "scope": "Unassigned or unresolved net; no inferred connections"}
        return {**selection, "kind": "pin", "pin": deepcopy(pin)}

    def select_component(self, component_id):
        if component_id not in self.components:
            raise ValueError(f"Unknown component ID: {component_id}")
        own_pins = self.component_pins.get(component_id, [])
        anchors = {}
        for p in own_pins:
            net_id = self.pins[p]["net_id"]
            if p in self.net_pins.get(net_id, []):
                anchors.setdefault(net_id, p)
        nets = [self.select_net(n, anchor_pin=p) for n, p in anchors.items()]
        related_pins = set(own_pins)
        related_components = {component_id}
        for net in nets:
            related_pins.update(net["pin_ids"])
            related_components.update(net["component_ids"])
        return {"kind": "component", "component": deepcopy(self.components[component_id]),
                "own_pin_ids": list(own_pins), "pin_ids": sorted(related_pins),
                "component_ids": sorted(related_components), "nets": [n["net"] for n in nets],
                "links": [link for net in nets for link in net["links"]],
                "scope": "Each net remains separate; no assumed conduction through the component"}

    def search(self, query, limit=100):
        if not isinstance(query, str) or len(query) > 200:
            raise ValueError("Search text must be at most 200 characters")
        if type(limit) is not int or not 1 <= limit <= 1000:
            raise ValueError("Search limit must be between 1 and 1000")
        query = query.strip().casefold()
        if not query:
            return {"items": [], "total": 0}
        matches = [{"kind": "component", "id": c["id"], "label": c["reference"]}
                   for c in self.components.values()
                   if any(query in text.casefold() for text in [c["reference"], *c["labels"]])]
        matches += [{"kind": "net", "id": n["id"], "label": n["name"]}
                    for n in self.nets.values() if query in n["name"].casefold()]
        return {"items": matches[:limit], "total": len(matches)}
