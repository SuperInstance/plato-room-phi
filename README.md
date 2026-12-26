# PLATO Room PRII

**PRII (PLATO Room Integration Index) computation for PLATO rooms.**

Inspired by Integrated Information Theory (Tononi), but computed from
practical heuristics rather than literal IIT:

- **Size** — log-scaled tile count (small rooms are penalised)
- **Integration** — word-overlap cross-references between tiles
- **Confidence diversity** — entropy of the confidence distribution

> **This is NOT literal IIT Phi.** Aaronson (2014) proved that trivial systems
> can achieve arbitrarily high Φ. PRII captures architectural coherence, not
> consciousness. See the IIT critique in flux-research.

## Why It Matters for PLATO

PLATO stores knowledge as tiles in rooms. Tile count is vanity. Integration is
the signal:

| Level | PRII Range | Meaning |
|-------|------------|---------|
| **Empty** | 0.00 – 0.05 | Empty or completely disconnected |
| **Fragmented** | 0.05 – 0.15 | Barely integrated, early-stage room |
| **Basic** | 0.15 – 0.30 | Coherent but simple knowledge |
| **Connected** | 0.30 – 0.50 | Well-integrated, useful knowledge |
| **Integrated** | 0.50 – 0.70 | Deeply interconnected expertise |
| **Coherent** | 0.70+ | Maximum integration |

## Installation

```bash
pip install plato-room-phi
```

## Quick Start

```python
from plato_room_phi import RoomPRII

prii = RoomPRII(plato_url="http://localhost:8847")

# Compute PRII for a specific room
result = prii.compute_for_room("fleet_orchestration")
print(f"PRII: {result['prii']:.3f} — {result['level']}")
print(f"Tiles: {result['tile_count']}, Status: {result['status']}")

# Scan all rooms
rooms = prii.scan_all_rooms(limit=50)
for r in rooms:
    print(f"{r['room']}: PRII={r['prii']:.4f} ({r['level']})")
```

`RoomPhi` remains an alias for `RoomPRII`, so existing callers keep working.

## API

### `RoomPRII(plato_url: str = "http://localhost:8847")`

Create a PRII instance pointing at your PLATO gateway.

### `compute_prii(tiles: List[Dict]) -> float`

Compute PRII from a list of tile dicts. Each tile should have `answer`,
`question`, and optionally `confidence` (default 0.5).

### `compute_for_room(room: str) -> Dict`

Fetch tiles from a room and compute its full PRII profile:

```python
{
    "room": "fleet_orchestration",
    "prii": 0.342,
    "level": "connected",
    "tile_count": 12,
    "status": "healthy"
}
```

### `scan_all_rooms(limit: int = 50) -> List[Dict]`

Scan the top N rooms by tile count, compute PRII for each, return sorted by
highest PRII.

### `prii_to_level(prii: float) -> str`

Convert a PRII value to its level label.

## How PRII is Calculated

1. **Size** — `log(tile_count) / log(1000)`, capped at 1.0, so a room with 10
   tiles scores about 0.33 and a room with 1000 tiles scores about 0.67.

2. **Integration** — the fraction of tile pairs that cross-reference each
   other. Two tiles cross-reference when they share at least three significant
   words (3+ characters) from their question and answer text.

3. **Confidence diversity** — the normalised Shannon entropy of the confidence
   distribution.

4. **PRII** — `size * (0.4 + 0.3 * integration + 0.3 * confidence_entropy)`,
   capped at 1.0. Size is the primary limiter for small rooms.

## License

MIT
